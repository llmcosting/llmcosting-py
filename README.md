# llmcosting

Zero-dependency Python CLI & library to estimate **real monthly LLM API costs** (with prompt caching, asymmetric output rates, and multi-turn agent loops), **VRAM sizing**, and **cloud GPU break-even**.

> **Full Interactive Web Calculators (Free, No Signup Required):**
> - **[LLMCosting — Monthly LLM API & Prompt Caching Calculator](https://llmcosting.com/)** (30+ models across 11 providers: OpenAI, Anthropic, Google, DeepSeek, xAI, Mistral, Qwen, Moonshot, Z.ai, MiniMax, and Groq)
> - **[Side-by-Side Model Comparison](https://llmcosting.com/compare/)**
> - **[Cloud GPU & Break-Even Calculator](https://llmcosting.com/gpu-pricing/)**
> - **[VRAM & KV-Cache Calculator](https://llmcosting.com/vram-calculator/)**

## Installation

```bash
pip install llmcosting
```

## CLI Quick Start

```bash
llmcosting --requests 200000 --in-tokens 4000 --out-tokens 1200 --cache 0.7 --in-rate 2 --out-rate 10
```

Estimate VRAM and compare against hourly cloud GPUs at the same time:

```bash
llmcosting --requests 500000 --in-tokens 3000 --out-tokens 1000 --cache 0.6 --vram 70 --quant q4 --gpu-hourly 2.5 --gpus 2
```

## Python API

```python
from llmcosting import estimate_monthly_api_cost, estimate_vram_gb, estimate_gpu_monthly

est = estimate_monthly_api_cost(
    requests=200_000,
    input_tokens=4_000,
    output_tokens=1_200,
    cache_hit_rate=0.7,
    input_rate_per_1m=2.0,
    output_rate_per_1m=10.0,
)
print(f"Monthly API cost: ${est.total_cost:.2f}")
```

## License

MIT
