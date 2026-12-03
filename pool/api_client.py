"""DeepSeek gateway client shared by the API scripts: retries, a usage ledger and per-key monthly caps.

Budget rule (user, 2026-12-01): each API key has 1000 RMB per month. Use a key up to API_MONTHLY_CAP_RMB (default
700) per month, then switch to the next key; when every key has reached its cap, stop and tell the user (they will
arrange more keys). Keys: LLM_API_KEY plus optional LLM_API_KEYS (comma-separated) in ../.env, all on LLM_API_BASE.
Optional daily pacing (API_PACE=1): a key's month spend may not exceed cap * day / days_in_month.
The gateway exposes no billing endpoint, so cost is estimated from token counts with API_PRICE_IN / API_PRICE_HIT /
API_PRICE_OUT (RMB per 1M tokens; defaults are DeepSeek's public list prices). Months follow China time (UTC+8).
Ledger: data/api_ledger/YYYY-MM.jsonl, one line per successful call with a short key fingerprint (sha256 prefix),
token counts and estimated RMB. No prompt text and no key is written anywhere.

python api_client.py            # this month's estimated spend per key
"""
import calendar
import datetime as dt
import hashlib
import json
import threading
import time
from pathlib import Path

import requests

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
ENV = dict(l.strip().split("=", 1) for l in open(ROOT / ".env", encoding="utf-8") if "=" in l and not l.startswith("#"))
URL = ENV["LLM_API_BASE"].rstrip("/") + "/chat/completions"
MODEL = ENV["LLM_API_MODEL"]
KEYS = [k.strip() for k in [ENV["LLM_API_KEY"]] + ENV.get("LLM_API_KEYS", "").split(",") if k.strip()]
KEYS = list(dict.fromkeys(KEYS))
CAP = float(ENV.get("API_MONTHLY_CAP_RMB", 700))
PACE = ENV.get("API_PACE", "0") == "1"
P_IN = float(ENV.get("API_PRICE_IN", 2.0))
P_HIT = float(ENV.get("API_PRICE_HIT", 0.2))
P_OUT = float(ENV.get("API_PRICE_OUT", 3.0))
LEDGER_DIR = ROOT / "data" / "api_ledger"
CN = dt.timezone(dt.timedelta(hours=8))


def fp(key):
    return hashlib.sha256(key.encode()).hexdigest()[:8]


class BudgetExhausted(RuntimeError):
    pass


_lock = threading.Lock()
_state = {"month": None, "spent": {}, "read_at": 0.0, "announced": set(), "exhausted": False,
          "refused": {}, "cooldown": {}, "reason": "cap"}
REFUSALS_TO_RETIRE = 5   # consecutive 401/402/403 (no success in between) before a key is retired for the month
COOLDOWN_S = 300         # after a single refusal the key rests this long (other keys are used meanwhile)


def _now():
    return dt.datetime.now(CN)


def _ledger(month):
    return LEDGER_DIR / f"{month}.jsonl"


def cost(u):
    """Estimated RMB of one call from its usage dict."""
    pin = u.get("prompt_tokens") or 0
    hit = u.get("prompt_cache_hit_tokens") or (u.get("prompt_tokens_details") or {}).get("cached_tokens") or 0
    out = u.get("completion_tokens") or 0
    return ((pin - hit) * P_IN + hit * P_HIT + out * P_OUT) / 1e6


def month_spent(month):
    """{key fingerprint: estimated RMB} for one month (calls without a fingerprint count for the first key)."""
    out = {}
    p = _ledger(month)
    if p.exists():
        for l in open(p, encoding="utf-8"):
            try:
                r = json.loads(l)
            except ValueError:
                continue
            k = r.get("key") or fp(KEYS[0])
            if r.get("exhausted"):  # the gateway refused the key (quota/auth): treat it as spent for this month
                out[k] = max(out.get(k, 0.0), 0.0) + 1e9
                continue
            out[k] = out.get(k, 0.0) + r.get("rmb", 0.0)
    return out


def _refused(key, status, text):
    """A 401/402/403. One refusal only rests the key (it can be a request-level block); REFUSALS_TO_RETIRE in a row
    retire it for the month in the shared ledger. The gateway's reason is printed and logged (key redacted)."""
    k = fp(key)
    with _lock:
        n = _state["refused"].get(k, 0) + 1
        _state["refused"][k] = n
        _state["cooldown"][k] = time.time() + COOLDOWN_S
        retire = n >= REFUSALS_TO_RETIRE
        if retire:
            LEDGER_DIR.mkdir(parents=True, exist_ok=True)
            with open(_ledger(_now().strftime("%Y-%m")), "a", encoding="utf-8") as f:
                f.write(json.dumps({"t": _now().isoformat(timespec="seconds"), "key": k, "exhausted": True,
                                    "status": status, "reason": text[:200], "rmb": 0.0}) + "\n")
            _state["spent"][k] = _state["spent"].get(k, 0.0) + 1e9
            _state["reason"] = "refused"
    print(f"[budget] key {k} refused by the gateway (HTTP {status}, {n} in a row): {text[:200]}"
          + ("; key retired for this month" if retire else f"; resting it {COOLDOWN_S}s"), flush=True)


def limit(now=None):
    now = now or _now()
    if not PACE:
        return CAP
    return CAP * now.day / calendar.monthrange(now.year, now.month)[1]


def _refresh():
    """Re-read the ledger at most once a minute so that concurrent scripts see each other's spend."""
    month = _now().strftime("%Y-%m")
    if month != _state["month"] or time.time() - _state["read_at"] > 60:
        _state.update(month=month, spent=month_spent(month), read_at=time.time())


def exhausted():
    return _state["exhausted"]


def _pick_key():
    while True:
        with _lock:
            _refresh()
            lim = limit()
            usable = [k for k in KEYS if _state["spent"].get(fp(k), 0.0) < lim]
            ready = [k for k in usable if _state["cooldown"].get(fp(k), 0.0) <= time.time()]
        if usable and not ready:  # every usable key is resting after a refusal: wait, do not give up
            time.sleep(10)
            continue
        break
    with _lock:
        if ready:
            k = ready[0]
            if fp(k) not in _state["announced"]:
                _state["announced"].add(fp(k))
                print(f"[budget] using key #{KEYS.index(k) + 1}/{len(KEYS)} ({fp(k)}): "
                      f"{_state['spent'].get(fp(k), 0.0):.1f} of {lim:.0f} RMB used this month", flush=True)
            return k
        why = ("were refused by the gateway or" if _state["reason"] == "refused" else "") + f" reached {lim:.0f} RMB"
        if not _state["exhausted"]:
            _state["exhausted"] = True
            print(f"[budget] ALL {len(KEYS)} key(s) {why} this month; stopping API calls", flush=True)
    raise BudgetExhausted(f"all API keys {why} this month")


def _record(key, script, u):
    rmb = cost(u)
    rec = {"t": _now().isoformat(timespec="seconds"), "key": fp(key), "script": script, "in": u.get("prompt_tokens"),
           "hit": u.get("prompt_cache_hit_tokens") or (u.get("prompt_tokens_details") or {}).get("cached_tokens"),
           "out": u.get("completion_tokens"), "rmb": round(rmb, 6)}
    with _lock:
        LEDGER_DIR.mkdir(parents=True, exist_ok=True)
        with open(_ledger(_now().strftime("%Y-%m")), "a", encoding="utf-8") as f:
            f.write(json.dumps(rec) + "\n")
        _state["spent"][fp(key)] = _state["spent"].get(fp(key), 0.0) + rmb


def call(messages, max_tokens, effort=None, script="api", temperature=None, timeout=300):
    """messages: a prompt string or a chat message list. Returns (response json, latency seconds).
    Raises BudgetExhausted when every key has reached its monthly cap."""
    if isinstance(messages, str):
        messages = [{"role": "user", "content": messages}]
    body = {"model": MODEL, "messages": messages, "max_tokens": max_tokens}
    if temperature is not None:
        body["temperature"] = temperature
    if effort == "off":
        body["thinking"] = {"type": "disabled"}
    elif effort:
        body["reasoning_effort"] = effort
    err = None
    attempt = 0
    while attempt < 8:
        key = _pick_key()  # raises BudgetExhausted when no key is left
        hdr = {"Authorization": "Bearer " + key, "Content-Type": "application/json"}
        t = time.time()
        try:
            r = requests.post(URL, headers=hdr, json=body, timeout=timeout)
            if r.status_code == 200:
                d = r.json()
                _state["refused"][fp(key)] = 0
                _record(key, script, d.get("usage") or {})
                return d, time.time() - t
            err = f"HTTP {r.status_code}: " + r.text.replace(key, "<key>")[:200]
            if r.status_code in (401, 402, 403):  # refused: rest this key, try another (no attempt used)
                _refused(key, r.status_code, r.text.replace(key, "<key>"))
                continue
            if r.status_code in (400, 404, 413, 422):  # the request itself is wrong: retrying cannot help
                raise RuntimeError(err)
        except requests.RequestException as e:
            err = type(e).__name__
        attempt += 1
        if attempt < 8:  # 429, 5xx and network errors: back off and retry
            time.sleep(min(60, 2 ** attempt + 1))
    raise RuntimeError(err)


def report():
    now = _now()
    month = now.strftime("%Y-%m")
    spent = month_spent(month)
    n = sum(1 for _ in open(_ledger(month), encoding="utf-8")) if _ledger(month).exists() else 0
    print(f"{month}: {n} calls; cap {limit(now):.0f} RMB per key{' (paced)' if PACE else ''}; "
          f"prices RMB/1M tokens: in {P_IN}, cache-hit {P_HIT}, out {P_OUT}")
    for i, k in enumerate(KEYS, 1):
        v = spent.get(fp(k), 0.0)
        note = "refused by the gateway this month" if v >= 1e9 else f"{v:.1f} RMB estimated"
        print(f"  key #{i} ({fp(k)}): {note}")


if __name__ == "__main__":
    report()
