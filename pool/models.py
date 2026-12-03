"""Model registry for the generation pool (conference + journal roster).

tag -> HF repo, GPUs per job (2 = tensor parallel on one Ampere node), node property, context limit, and whether the
model must run in bf16 (Ampere only; fp16 overflows for Gemma/Phi/GLM/llm-jp). 'gpu48' = any 48 GB card (A6000 or
RTX 8000). The API model 'deepseek' is listed for completeness (runs on the workstation through api_client.py).
"""

MODELS = {
    # conference pool
    "qwen1.5b": dict(repo="Qwen/Qwen2.5-1.5B-Instruct", family="Qwen2.5", size=1.5, gpus=1, node="gpu48", ctx=32768),
    "llama3b": dict(repo="unsloth/Llama-3.2-3B-Instruct", family="Llama-3", size=3, gpus=1, node="gpu48", ctx=131072),
    "qwen7b": dict(repo="Qwen/Qwen2.5-7B-Instruct", family="Qwen2.5", size=7, gpus=1, node="gpu48", ctx=32768),
    "llama8b": dict(repo="unsloth/Meta-Llama-3.1-8B-Instruct", family="Llama-3", size=8, gpus=1, node="gpu48",
                    ctx=131072),
    "gemma9b": dict(repo="unsloth/gemma-2-9b-it", family="Gemma", size=9, gpus=1, node="ampere", ctx=8192),
    # journal: scale ladder
    "qwen3b": dict(repo="Qwen/Qwen2.5-3B-Instruct", family="Qwen2.5", size=3, gpus=1, node="gpu48", ctx=32768),
    "qwen14b": dict(repo="Qwen/Qwen2.5-14B-Instruct", family="Qwen2.5", size=14, gpus=1, node="gpu48", ctx=32768),
    "qwen32b": dict(repo="Qwen/Qwen2.5-32B-Instruct-AWQ", family="Qwen2.5", size=32, gpus=1, node="ampere",
                    ctx=32768, quant="awq"),
    "qwen72b": dict(repo="Qwen/Qwen2.5-72B-Instruct-AWQ", family="Qwen2.5", size=72, gpus=2, node="ampere",
                    ctx=32768, quant="awq"),
    "llama70b": dict(repo="casperhansen/llama-3.3-70b-instruct-awq", family="Llama-3", size=70, gpus=2,
                     node="ampere", ctx=131072, quant="awq"),
    # journal: other families
    "gemma3_12b": dict(repo="unsloth/gemma-3-12b-it", family="Gemma", size=12, gpus=1, node="ampere", ctx=131072),
    "phi3.5": dict(repo="microsoft/Phi-3.5-mini-instruct", family="Phi", size=3.8, gpus=1, node="ampere",
                   ctx=131072),
    "phi4": dict(repo="microsoft/phi-4", family="Phi", size=14, gpus=1, node="ampere", ctx=16384),
    "glm4": dict(repo="THUDM/glm-4-9b-chat-hf", family="GLM-4", size=9, gpus=1, node="ampere", ctx=131072),
    "mistral24b": dict(repo="unsloth/Mistral-Small-24B-Instruct-2501", family="Mistral", size=24, gpus=2,
                       node="ampere", ctx=32768),
    # journal: Japanese-native
    "swallow8b": dict(repo="tokyotech-llm/Llama-3.1-Swallow-8B-Instruct-v0.3", family="Swallow (Llama-3.1)", size=8,
                      gpus=1, node="gpu48", ctx=131072),
    "llmjp13b": dict(repo="llm-jp/llm-jp-3-13b-instruct", family="llm-jp-3", size=13, gpus=1, node="ampere",
                     ctx=4096),
    # API
    "deepseek": dict(repo="deepseek-v4.1-flash (gateway)", family="DeepSeek", size=None, gpus=0, node="api",
                     ctx=131072),
}


def repo(tag):
    return MODELS[tag]["repo"]
