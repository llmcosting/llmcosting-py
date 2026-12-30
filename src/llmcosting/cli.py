"""Command-line interface for llmcosting."""

import argparse
from . import estimate_monthly_api_cost, estimate_vram_gb, estimate_gpu_monthly


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="llmcosting",
        description="Estimate monthly LLM API costs with prompt caching, VRAM sizing, and cloud GPU break-even.",
    )
    parser.add_argument("--requests", type=int, default=100_000, help="Monthly requests (default: 100000)")
    parser.add_argument("--in-tokens", type=int, default=2_000, help="Avg input tokens/request (default: 2000)")
    parser.add_argument("--out-tokens", type=int, default=500, help="Avg output tokens/request (default: 500)")
    parser.add_argument("--cache", type=float, default=0.0, help="Prompt cache hit rate 0..1 (default: 0.0)")
    parser.add_argument("--in-rate", type=float, default=2.0, help="Input rate $/1M tokens (default: 2.0)")
    parser.add_argument("--out-rate", type=float, default=10.0, help="Output rate $/1M tokens (default: 10.0)")
    parser.add_argument("--cache-disc", type=float, default=0.9, help="Cache discount 0..1 (default: 0.9)")
    parser.add_argument("--turns", type=int, default=1, help="Avg agent/chat turns per request (default: 1)")
    parser.add_argument("--vram", type=float, default=None, help="Model size in billions for quick VRAM estimate")
    parser.add_argument("--quant", type=str, default="q4", help="Quantization: fp16 | fp8 | q4 (default: q4)")
    parser.add_argument("--gpu-hourly", type=float, default=None, help="Hourly cloud GPU rate in USD")
    parser.add_argument("--gpus", type=int, default=1, help="Number of GPUs (default: 1)")
    args = parser.parse_args()

    api = estimate_monthly_api_cost(
        requests=args.requests,
        input_tokens=args.in_tokens,
        output_tokens=args.out_tokens,
        cache_hit_rate=args.cache,
        input_rate_per_1m=args.in_rate,
        output_rate_per_1m=args.out_rate,
        cache_discount=args.cache_disc,
        turns=args.turns,
    )

    print("\n=== LLMCosting Monthly API Estimate ===")
    print(f"Total calls/mo:        {api.total_calls:,}")
    print(f"Input tokens/mo:       {api.total_input_tokens / 1e6:.2f}M (eff. ${api.effective_input_rate:.3f}/1M)")
    print(f"Output tokens/mo:      {api.total_output_tokens / 1e6:.2f}M")
    print(f"Input cost/mo:         ${api.input_cost:.2f}")
    print(f"Output cost/mo:        ${api.output_cost:.2f}")
    print(f"TOTAL API COST/MO:     ${api.total_cost:.2f} (${api.cost_per_request:.5f}/req)")

    if args.vram is not None:
        v = estimate_vram_gb(params_b=args.vram, quant=args.quant)
        print("\n=== Quick VRAM Estimate ===")
        print(f"Model:                 {v['params_b']}B ({v['quant']})")
        print(f"Weights only:          ~{v['weights_gb']:.1f} GB")
        print(f"With KV/overhead:      ~{v['estimated_total_gb']:.1f} GB")

    if args.gpu_hourly is not None:
        g = estimate_gpu_monthly(hourly_rate=args.gpu_hourly, gpus=args.gpus)
        diff = g["monthly_cost"] - api.total_cost
        verdict = (
            f"API is cheaper by ${diff:.2f}/mo"
            if diff > 0
            else f"Self-hosted GPU saves ${abs(diff):.2f}/mo"
        )
        print("\n=== Cloud GPU Break-Even ===")
        print(f"GPU cluster ({g['gpus']}x @ ${g['hourly_rate']}/hr): ${g['monthly_cost']:.2f}/mo (730h)")
        print(f"Verdict:               {verdict}")

    print("\nCompare 30+ live models across 11 providers: https://llmcosting.com/")
    print("Cloud GPU & VRAM calculators: https://llmcosting.com/gpu-pricing/ | https://llmcosting.com/vram-calculator/\n")


if __name__ == "__main__":
    main()
