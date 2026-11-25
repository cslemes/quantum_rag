"""Conservative public-price quotes; no inference or credential access."""

from datetime import UTC, datetime
from decimal import Decimal, InvalidOperation


def _amount(value):
    try:
        result = Decimal(str(value))
    except InvalidOperation as exc:
        raise ValueError("Invalid price") from exc
    if not result.is_finite() or result < 0:
        raise ValueError("Price must be finite and nonnegative")
    return result


def price_upper(quote):
    model = quote["model"]
    prices = [model["pricing"]]
    endpoints = quote["endpoints"]["endpoints"]
    if not endpoints:
        raise ValueError("No provider prices available")
    prices.extend(endpoint["pricing"] for endpoint in endpoints)
    expanded = []
    for pricing in prices:
        expanded.append(pricing)
        expanded.extend(pricing.get("overrides") or [])
    input_rates, output_rates = [], []
    for pricing in expanded:
        input_rates.append(_amount(pricing["prompt"]))
        output_rates.append(_amount(pricing["completion"]))
        for name in ("input_cache_read", "input_cache_write"):
            if pricing.get(name) is not None:
                input_rates.append(_amount(pricing[name]))
        for name in ("request", "image", "web_search", "internal_reasoning"):
            if pricing.get(name) is not None and _amount(pricing[name]) != 0:
                raise ValueError(f"Unsupported additional fee: {name}")
    return [float(max(input_rates) * 1_000_000), float(max(output_rates) * 1_000_000)]


def eligible_endpoints(quote, caps):
    if len(caps) != 2:
        raise ValueError("Two price caps required")
    caps = [float(_amount(value)) for value in caps]
    eligible = []
    for endpoint in quote["endpoints"]["endpoints"]:
        try:
            rates = price_upper(
                {
                    "model": {"pricing": endpoint["pricing"]},
                    "endpoints": {"endpoints": [endpoint]},
                }
            )
        except ValueError:
            continue
        if all(rate <= cap for rate, cap in zip(rates, caps, strict=True)):
            eligible.append(endpoint)
    if not eligible:
        raise ValueError("No provider within prepared price caps")
    return eligible


def collection_budget(quote, *, max_calls, max_input_tokens, max_tokens, headroom, price_caps=None):
    for count in (max_calls, max_input_tokens, max_tokens):
        if type(count) is not int or count <= 0:
            raise ValueError("Positive integer limits required")
    if type(headroom) is not int or headroom < 0:
        raise ValueError("Invalid reasoning headroom")
    eligible = eligible_endpoints(quote, price_caps) if price_caps is not None else []
    rates = (
        [float(_amount(v)) for v in price_caps] if price_caps is not None else price_upper(quote)
    )
    total_output = max_tokens + headroom
    per_call = (
        Decimal(str(rates[0])) * max_input_tokens + Decimal(str(rates[1])) * total_output
    ) / 1_000_000
    return dict(
        price_upper_usd_per_mtok=rates,
        total_output_token_cap=total_output,
        per_call_upper_usd=float(per_call),
        all_calls_upper_usd=float(per_call * max_calls),
        max_calls=max_calls,
        max_input_tokens=max_input_tokens,
        max_tokens=max_tokens,
        headroom=headroom,
        pricing_policy="capped_routes" if price_caps is not None else "all_routes",
        eligible_providers=[e.get("provider_name", "unknown") for e in eligible],
        eligible_endpoint_tags=sorted({e["tag"] for e in eligible if e.get("tag")}),
        basis="Enforced routing price caps"
        if price_caps is not None
        else "Maximum listed provider/time-window prices; no cache discount",
        excludes="Credit purchase fees/taxes; not charged by inference collector",
    )


def fetch_quote(model_id):
    import json
    import urllib.request

    from qcagent.distill.listing import LISTING_URL, listing_entry

    entry = listing_entry(model_id)
    endpoint_url = f"{LISTING_URL}/{entry['canonical_slug']}/endpoints"
    with urllib.request.urlopen(endpoint_url, timeout=30) as response:
        endpoints = json.load(response)["data"]
    return dict(
        retrieved_at=datetime.now(UTC).isoformat(),
        source=LISTING_URL,
        endpoint_source=endpoint_url,
        model=entry,
        endpoints=endpoints,
    )


def check_live_quote(manifest, quote, profile):
    """Run before a paid client exists; changed prices/identity require a new preparation."""
    entry = quote["model"]
    if entry["id"] != profile.model or entry["canonical_slug"] != manifest["canonical_slug"]:
        raise ValueError("Teacher snapshot changed")
    if profile.reasoning_effort not in entry.get("reasoning", {}).get("supported_efforts", []):
        raise ValueError("Teacher no longer advertises the selected reasoning effort")
    capped = manifest.get("budget", {}).get("pricing_policy") == "capped_routes"
    if capped:
        endpoints = eligible_endpoints(quote, manifest["price_upper_usd_per_mtok"])
        tags = manifest.get("budget", {}).get("eligible_endpoint_tags", [])
        if tags and not set(tags).intersection(e.get("tag") for e in endpoints):
            raise ValueError("No prepared provider endpoint within price caps")
    if not capped and any(
        live > bound
        for live, bound in zip(
            price_upper(quote), manifest["price_upper_usd_per_mtok"], strict=True
        )
    ):
        raise ValueError("Live prices exceed the prepared price bounds")
    output = manifest["max_tokens"] + profile.max_tokens_headroom
    if entry["context_length"] < output + manifest["max_input_tokens"]:
        raise ValueError("Teacher context capacity changed")
    if entry["top_provider"].get("max_completion_tokens", 0) < output:
        raise ValueError("Teacher output capacity changed")
