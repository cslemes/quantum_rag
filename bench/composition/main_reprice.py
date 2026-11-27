"""Bounded operational price amendment; the scientific preparation stays immutable."""

import argparse
import copy
import hashlib
import json
from decimal import Decimal
from pathlib import Path

from bench.composition.budget import check_live_quote
from bench.composition.main_preparation import _digest


def amend_prices(parent, quote, profile):
    if parent["manifest_sha256"] != _digest(
        {k: v for k, v in parent.items() if k != "manifest_sha256"}
    ):
        raise ValueError("Unsealed parent preparation")
    if parent["profile"] != profile.model_dump(mode="json"):
        raise ValueError("Parent teacher profile changed")
    if parent["global_ceiling_usd"] != 10 or parent["price_upper_usd_per_mtok"] != [0.042, 0.25]:
        raise ValueError("Unexpected parent budget")
    if parent["budget"]["eligible_endpoint_tags"] != ["particle-ai/us/flex"]:
        raise ValueError("Unexpected parent route")
    amended = copy.deepcopy(parent)
    caps = [0.042, 0.275]
    per_call = (
        Decimal(str(caps[0])) * parent["max_input_tokens"]
        + Decimal(str(caps[1])) * (parent["max_tokens"] + profile.max_tokens_headroom)
    ) / Decimal(1000000)
    amended["price_upper_usd_per_mtok"] = caps
    amended["budget"]["price_upper_usd_per_mtok"] = caps
    amended["budget"]["per_call_upper_usd"] = float(per_call)
    amended["pricing_amendment"] = dict(
        version="main-price-amendment-v1",
        parent_preparation_sha256=parent["manifest_sha256"],
        authorization_basis="User-approved small rate flexibility; USD10 total unchanged",
        output_cap_increase_fraction=0.10,
        global_ceiling_unchanged=True,
        route_unchanged=True,
        quote_sha256=_digest(quote),
        implementation_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    )
    check_live_quote(amended, quote, profile)
    amended["operational_sha256"] = _digest(amended)
    return amended


def verify_amendment(parent, amendment, quote, profile):
    expected = amend_prices(parent, quote, profile)
    if expected != amendment:
        raise ValueError("Price amendment/source hash mismatch")
    return amendment


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("prepare", "collect"))
    parser.add_argument("--prepared", type=Path, required=True)
    parser.add_argument("--quote", type=Path, required=True)
    parser.add_argument("--amendment", type=Path, required=True)
    parser.add_argument("--env-file", type=Path, default=Path(".env"))
    parser.add_argument("--authorize-spend", type=float)
    args = parser.parse_args(argv)
    from bench.composition.main_preparation import (
        ROOT,
        batch_manifest,
        require_calibration_ready,
        verify_main,
    )
    from qcagent.llm.profiles import build_client, get_profile

    parent = verify_main(args.prepared)
    profile = get_profile(parent["profile"]["name"])
    quote = json.loads(args.quote.read_text())
    if args.mode == "prepare":
        amended = amend_prices(parent, quote, profile)
        # Exclusive creation preserves previous operational evidence.
        with args.amendment.open("x", encoding="utf-8") as stream:
            json.dump(amended, stream, indent=2)
        print(
            json.dumps(
                dict(
                    operational_sha256=amended["operational_sha256"],
                    caps=amended["price_upper_usd_per_mtok"],
                    per_call_upper_usd=amended["budget"]["per_call_upper_usd"],
                    global_ceiling_usd=amended["global_ceiling_usd"],
                )
            )
        )
        return
    if args.authorize_spend is None:
        parser.error("Explicit global --authorize-spend required")
    amended = verify_amendment(parent, json.loads(args.amendment.read_text()), quote, profile)
    folder = ROOT / "results/composition-main-collection-v1"
    require_calibration_ready(folder, parent["manifest_sha256"])
    from bench.composition.budget import fetch_quote
    from bench.composition.main_collection import collect_main

    check_live_quote(amended, fetch_quote(profile.model), profile)
    rows = [
        json.loads(line) for line in (args.prepared / "remainder.jsonl").read_text().splitlines()
    ]
    result = collect_main(
        rows,
        manifest=batch_manifest(amended, rows),
        profile=profile,
        out_dir=folder / "remainder",
        budget_dir=folder / "global-budget",
        baseline=parent["baseline"],
        authorize_spend=args.authorize_spend,
        client_factory=lambda p: build_client(p, env_file=args.env_file),
    )
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
