"""Zero-dependency LLM API, prompt caching, VRAM, and cloud GPU cost estimator."""

from dataclasses import dataclass

__version__ = "1.0.0"


@dataclass
class ApiCostEstimate:
    total_calls: int
    total_input_tokens: int
    total_output_tokens: int
    effective_input_rate: float
    input_cost: float
    output_cost: float
    total_cost: float
    cost_per_request: float


def estimate_monthly_api_cost(
    requests: int = 100_000,
    input_tokens: int = 2_000,
    output_tokens: int = 500,
    cache_hit_rate: float = 0.0,
    input_rate_per_1m: float = 2.0,
    output_rate_per_1m: float = 10.0,
    cache_discount: float = 0.9,
    turns: int = 1,
) -> ApiCostEstimate:
    total_calls = requests * turns
    total_in = total_calls * input_tokens
    total_out = total_calls * output_tokens
    cached_rate = input_rate_per_1m * (1.0 - cache_discount)
    eff_in_rate = (1.0 - cache_hit_rate) * input_rate_per_1m + cache_hit_rate * cached_rate
    in_cost = (total_in / 1_000_000) * eff_in_rate
    out_cost = (total_out / 1_000_000) * output_rate_per_1m
    total = in_cost + out_cost
    return ApiCostEstimate(
        total_calls=total_calls,
        total_input_tokens=total_in,
        total_output_tokens=total_out,
        effective_input_rate=eff_in_rate,
        input_cost=in_cost,
        output_cost=out_cost,
        total_cost=total,
        cost_per_request=total / max(requests, 1),
    )


def estimate_vram_gb(params_b: float = 70.0, quant: str = "q4", overhead_factor: float = 1.2) -> dict:
    bytes_map = {"fp16": 2.0, "bf16": 2.0, "fp8": 1.0, "int8": 1.0, "q4": 0.6, "int4": 0.6}
    bpp = bytes_map.get(quant.lower(), 0.6)
    weights_gb = params_b * bpp
    return {
        "params_b": params_b,
        "quant": quant.upper(),
        "weights_gb": weights_gb,
        "estimated_total_gb": weights_gb * overhead_factor,
    }


def estimate_gpu_monthly(hourly_rate: float = 2.5, gpus: int = 1, hours_per_month: int = 730) -> dict:
    return {
        "gpus": gpus,
        "hourly_rate": hourly_rate,
        "monthly_cost": hourly_rate * gpus * hours_per_month,
    }
