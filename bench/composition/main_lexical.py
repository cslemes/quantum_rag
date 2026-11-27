"""Main-dataset lexical review ranking; development fitting, never semantic clearance."""

import hashlib
import json
from pathlib import Path

from bench.composition.audit import normalize_statement
from bench.composition.lexical import PARAPHRASES, similarity

METRICS = (
    "normalized_token_jaccard_v1",
    "normalized_char_3gram_jaccard_v1",
    "normalized_char_4gram_jaccard_v1",
    "normalized_char_5gram_jaccard_v1",
)
LIMITATION = (
    "Calibration-set recall only: 30 authored positives and 30 near-negatives, "
    "not independent held-out evidence. This lexical screen orders contract review; "
    "neither a flag nor absence of flags grants semantic clearance or automatic rejection."
)


def _digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


def _development(catalog):
    ids = {
        i for key, values in catalog.partitions.items() if key.startswith("dev_") for i in values
    }
    source = sorted(
        (
            {"id": t.public.id, "statement": t.public.statement}
            for t in catalog.tasks
            if t.public.id in ids
        ),
        key=lambda row: row["id"],
    )
    if len(source) != 30 or {row["id"] for row in source} != ids:
        raise ValueError("Expected exactly 30 development statements")
    return source


def _encode(text, metric):
    text = normalize_statement(text)
    if metric == METRICS[0]:
        return set(text.split())
    if metric not in METRICS:
        raise ValueError("Unknown lexical metric")
    width = int(metric.split("_")[2][0])
    return {text[i : i + width] for i in range(max(1, len(text) - width + 1))}


def calibrate_main_lexical(catalog) -> dict:
    """Freeze the lowest-FPR candidate at full authored-positive recall, dev only.

    Candidate order is fixed before looking at final text. Ties keep the first
    metric (the baseline); thresholds are not comparable across metrics.
    """
    source = _development(catalog)
    statements = {row["id"]: row["statement"] for row in source}
    raw = PARAPHRASES.read_bytes()
    fixture = json.loads(raw)
    examples = fixture["pairs"]
    if len(examples) != 30 or {p["task_id"] for p in examples} != set(statements):
        raise ValueError("Fixture must cover each development task exactly once")
    candidates = []
    for metric in METRICS:
        pairs = []
        for example in examples:
            for label in ("positive", "negative"):
                if not example[label] or not example[label + "_rationale"]:
                    raise ValueError("Every label needs text and a contract rationale")
                pairs.append(
                    dict(
                        task_id=example["task_id"],
                        label=label,
                        similarity=similarity(
                            _encode(statements[example["task_id"]], metric),
                            _encode(example[label], metric),
                        ),
                    )
                )
        positives = [p["similarity"] for p in pairs if p["label"] == "positive"]
        negatives = [p["similarity"] for p in pairs if p["label"] == "negative"]
        threshold = min(positives)
        false_positives = sum(score >= threshold for score in negatives)
        candidates.append(
            dict(
                metric=metric,
                review_at=threshold,
                positive_pairs=len(positives),
                negative_pairs=len(negatives),
                false_negatives=0,
                false_positives=false_positives,
                recall=1.0,
                false_positive_rate=false_positives / len(negatives),
                pairs=pairs,
            )
        )
    selected = min(candidates, key=lambda candidate: candidate["false_positive_rate"])
    policy = dict(
        **selected,
        version="main-lexical-v1",
        candidates=candidates,
        selection_rule="minimize_dev_FPR_at_full_positive_recall; ties_use_fixed_metric_order",
        candidate_order=list(METRICS),
        threshold_rule="highest_threshold_covering_all_authored_development_positives",
        task_ids=list(statements),
        source_sha256=_digest(source),
        fixture_sha256=hashlib.sha256(raw).hexdigest(),
        implementation_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        label_basis="reviewed_exact_contract_development_paraphrases",
        validation_status="calibration_fixture_only",
        discriminative_on_fixture=selected["false_positive_rate"] < 1,
        automatic_rejection=False,
        semantic_clearance=False,
        provenance=fixture["provenance"],
        limitation=LIMITATION,
    )
    policy["policy_sha256"] = _digest(policy)
    return policy


def screen_main_lexical(rows, catalog, policy) -> dict:
    """Apply an already frozen policy; never fit to rows or final statements."""
    if policy.get("policy_sha256") != _digest(
        {key: value for key, value in policy.items() if key != "policy_sha256"}
    ):
        raise ValueError("Frozen policy digest mismatch")
    if policy["source_sha256"] != _digest(_development(catalog)):
        raise ValueError("Frozen policy development source mismatch")
    if policy["fixture_sha256"] != hashlib.sha256(PARAPHRASES.read_bytes()).hexdigest():
        raise ValueError("Frozen policy fixture mismatch")
    if policy["implementation_sha256"] != hashlib.sha256(Path(__file__).read_bytes()).hexdigest():
        raise ValueError("Frozen policy implementation mismatch")
    metric = policy["metric"]
    encoded = {t.public.id: _encode(t.public.statement, metric) for t in catalog.tasks}
    nearest, review = [], []
    for row in rows:
        mine = _encode(row["statement"], metric)
        scores = [
            dict(training_id=row["id"], task_id=tid, similarity=similarity(mine, other))
            for tid, other in encoded.items()
        ]
        scores.sort(key=lambda pair: (-pair["similarity"], pair["task_id"]))
        nearest.append(scores[0])
        review.extend(pair for pair in scores if pair["similarity"] >= policy["review_at"])
    return dict(
        policy_sha256=policy["policy_sha256"],
        metric=metric,
        review_at=policy["review_at"],
        nearest=nearest,
        review_pairs=review,
        status="review_required" if review else "no_flags_in_lexical_scope",
        semantic_clearance=False,
        automatic_rejection=False,
        limitation=LIMITATION,
    )
