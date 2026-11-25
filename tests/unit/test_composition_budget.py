import pytest

from bench.composition.budget import collection_budget, price_upper


def quote():
    return {
        "model": {
            "id": "model-1017",
            "canonical_slug": "model-20261017",
            "pricing": {
                "prompt": "0.00000015",
                "completion": "0.0000006",
                "overrides": [{"prompt": "0.0000003", "completion": "0.0000012"}],
            },
        },
        "endpoints": {
            "endpoints": [{"pricing": {"prompt": "0.0000006", "completion": "0.0000024"}}]
        },
    }


def test_budget_includes_provider_upper_prices_and_reasoning():
    assert price_upper(quote()) == [0.6, 2.4]
    budget = collection_budget(
        quote(), max_calls=600, max_input_tokens=4096, max_tokens=2048, headroom=32000
    )
    assert budget["total_output_token_cap"] == 34048
    assert budget["per_call_upper_usd"] == pytest.approx(0.0841728)
    assert budget["all_calls_upper_usd"] == pytest.approx(50.50368)


@pytest.mark.parametrize("price", ["nan", "inf", "-1", None])
def test_untrustworthy_prices_are_refused(price):
    data = quote()
    data["endpoints"]["endpoints"][0]["pricing"]["completion"] = price
    with pytest.raises(ValueError):
        price_upper(data)


def test_unknown_positive_fee_is_refused():
    data = quote()
    data["model"]["pricing"]["request"] = "0.01"
    with pytest.raises(ValueError, match="fee"):
        price_upper(data)


def test_live_price_or_snapshot_change_refuses_prepared_budget():
    from types import SimpleNamespace

    from bench.composition.budget import check_live_quote

    data = quote()
    data["model"].update(
        reasoning={"supported_efforts": ["high"]},
        context_length=100000,
        top_provider={"max_completion_tokens": 40000},
    )
    profile = SimpleNamespace(
        model="model-1017", reasoning_effort="high", max_tokens_headroom=32000
    )
    manifest = dict(
        canonical_slug="model-20261017",
        price_upper_usd_per_mtok=[0.6, 2.4],
        max_tokens=2048,
        max_input_tokens=4096,
    )
    check_live_quote(manifest, data, profile)
    data["endpoints"]["endpoints"][0]["pricing"]["completion"] = "0.000003"
    with pytest.raises(ValueError, match="prices"):
        check_live_quote(manifest, data, profile)
    data["model"]["canonical_slug"] = "another-snapshot"
    with pytest.raises(ValueError, match="snapshot"):
        check_live_quote(manifest, data, profile)


def test_explicit_price_caps_ignore_expensive_routes_but_require_a_matching_route():
    data = quote()
    data["endpoints"]["endpoints"].append(
        {
            "provider_name": "Ambient",
            "pricing": {"prompt": "0.000000035", "completion": "0.00000015"},
        }
    )
    kwargs = dict(
        max_calls=600,
        max_input_tokens=4096,
        max_tokens=2048,
        headroom=32000,
        price_caps=[0.035, 0.15],
    )
    result = collection_budget(data, **kwargs)
    assert result["all_calls_upper_usd"] == pytest.approx(3.150336)
    assert result["price_upper_usd_per_mtok"] == [0.035, 0.15]
    data["endpoints"]["endpoints"].pop()
    with pytest.raises(ValueError, match="No provider"):
        collection_budget(data, **kwargs)


def test_live_capped_routes_allow_expensive_alternatives_but_not_missing_cheap_route():
    from types import SimpleNamespace

    from bench.composition.budget import check_live_quote

    data = quote()
    data["model"].update(
        reasoning={"supported_efforts": ["high"]},
        context_length=100000,
        top_provider={"max_completion_tokens": 40000},
    )
    data["endpoints"]["endpoints"].append(
        {
            "provider_name": "Ambient",
            "pricing": {"prompt": "0.000000035", "completion": "0.00000015"},
        }
    )
    manifest = dict(
        canonical_slug="model-20261017",
        price_upper_usd_per_mtok=[0.042, 0.18],
        max_tokens=2048,
        max_input_tokens=4096,
        budget={"pricing_policy": "capped_routes"},
    )
    profile = SimpleNamespace(
        model="model-1017",
        reasoning_effort="high",
        max_tokens_headroom=32000,
    )
    check_live_quote(manifest, data, profile)
    data["endpoints"]["endpoints"].pop()
    with pytest.raises(ValueError, match="No provider"):
        check_live_quote(manifest, data, profile)
