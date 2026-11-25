import copy
import json
from pathlib import Path

import pytest

from bench.composition.main_reprice import amend_prices
from qcagent.llm.profiles import get_profile

ROOT = Path(__file__).resolve().parents[2]


def inputs():
    manifest = json.loads((ROOT / "bench/composition/main-ready-v1/manifest.json").read_text())
    quote = json.loads(
        (ROOT / "results/composition-main-preflight-v2/teacher_quote.json").read_text()
    )
    profile = get_profile(manifest["profile"]["name"])
    return manifest, quote, profile


def test_price_amendment_preserves_scientific_package_and_global_ceiling():
    parent, quote, profile = inputs()
    original = copy.deepcopy(parent)
    result = amend_prices(parent, quote, profile)
    assert parent == original
    assert result["price_upper_usd_per_mtok"] == [0.042, 0.275]
    assert result["global_ceiling_usd"] == 10
    assert result["budget"]["eligible_endpoint_tags"] == ["particle-ai/us/flex"]
    assert result["manifest_sha256"] == parent["manifest_sha256"]
    assert result["bundle_sha256"] == parent["bundle_sha256"]
    assert result["pricing_amendment"]["parent_preparation_sha256"] == parent["manifest_sha256"]
    assert result["budget"]["per_call_upper_usd"] == pytest.approx(0.009535232)


def test_changed_route_or_price_above_small_flexibility_fails():
    parent, quote, profile = inputs()
    quote["endpoints"]["endpoints"] = [
        e for e in quote["endpoints"]["endpoints"] if e.get("tag") != "particle-ai/us/flex"
    ]
    with pytest.raises(ValueError):
        amend_prices(parent, quote, profile)


def test_unsealed_parent_is_rejected():
    parent, quote, profile = inputs()
    parent["global_ceiling_usd"] = 100
    with pytest.raises(ValueError, match="parent"):
        amend_prices(parent, quote, profile)


def test_operational_amendment_is_immutable():
    from bench.composition.main_reprice import verify_amendment

    parent, quote, profile = inputs()
    result = amend_prices(parent, quote, profile)
    assert verify_amendment(parent, result, quote, profile) == result
    result["counts"]["remainder"] = 1
    with pytest.raises(ValueError, match="amendment"):
        verify_amendment(parent, result, quote, profile)


def test_same_route_above_cap_remains_blocked():
    parent, quote, profile = inputs()
    quote["endpoints"]["endpoints"] = [
        e for e in quote["endpoints"]["endpoints"] if e.get("tag") == "particle-ai/us/flex"
    ]
    quote["endpoints"]["endpoints"][0]["pricing"]["completion"] = "0.0000003"
    with pytest.raises(ValueError):
        amend_prices(parent, quote, profile)
