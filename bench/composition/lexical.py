"""Development-only lexical review calibration, never a semantic acceptance gate."""

import hashlib
import json
from pathlib import Path

from bench.composition.audit import normalize_statement

PARAPHRASES = Path(__file__).with_name("development_paraphrases.json")


def tokens(statement):
    return set(normalize_statement(statement).split())


def similarity(left, right):
    return len(left & right) / len(left | right) if left or right else 1.0


def calibrate_lexical(catalog):
    """Maximize the review threshold subject to full authored-positive coverage.

    This deliberately favors review recall over precision. Near-negative false
    positives measure workload; lexical overlap cannot certify semantic identity.
    Only public development statements and the versioned fixture select policy.
    """
    ids = {
        i for key, values in catalog.partitions.items() if key.startswith("dev_") for i in values
    }
    tasks = sorted((t for t in catalog.tasks if t.public.id in ids), key=lambda t: t.public.id)
    encoded = {t.public.id: tokens(t.public.statement) for t in tasks}
    raw = PARAPHRASES.read_bytes()
    fixture = json.loads(raw)
    examples = fixture["pairs"]
    if len(examples) != len(ids) or {p["task_id"] for p in examples} != ids:
        raise ValueError("Paraphrase fixture must cover each development task exactly once")
    pairs = []
    for example in examples:
        for label in ("positive", "negative"):
            if not example[label] or not example[label + "_rationale"]:
                raise ValueError("Every calibration label needs text and a contract rationale")
            pairs.append(
                dict(
                    task_id=example["task_id"],
                    label=label,
                    similarity=similarity(encoded[example["task_id"]], tokens(example[label])),
                )
            )
    positives = [p["similarity"] for p in pairs if p["label"] == "positive"]
    negatives = [p["similarity"] for p in pairs if p["label"] == "negative"]
    threshold = min(positives)
    false_negatives = sum(score < threshold for score in positives)
    false_positives = sum(score >= threshold for score in negatives)
    source = [dict(id=t.public.id, statement=t.public.statement) for t in tasks]
    return dict(
        metric="normalized_token_jaccard_v1",
        validation_status="validated_development_fixture",
        fixture_sha256=hashlib.sha256(raw).hexdigest(),
        task_ids=[t.public.id for t in tasks],
        source_sha256=hashlib.sha256(json.dumps(source, sort_keys=True).encode()).hexdigest(),
        paraphrases_sha256=hashlib.sha256(raw).hexdigest(),
        label_basis="reviewed_exact_contract_development_paraphrases",
        threshold_rule="highest_threshold_covering_all_authored_development_positives",
        review_at=threshold,
        positive_pairs=len(positives),
        negative_pairs=len(negatives),
        false_negatives=false_negatives,
        false_positives=false_positives,
        recall=1 - false_negatives / len(positives),
        false_positive_rate=false_positives / len(negatives),
        automatic_rejection=False,
        provenance=fixture["provenance"],
        limitation=(
            "Calibration-set recall only; 30 authored rewrites are not an independent "
            "test set or general paraphrase guarantee. Near-negatives may all be flagged. "
            "A lexical flag requests contract review; absence of a flag is not semantic clearance."
        ),
        pairs=pairs,
    )


def screen_lexical(rows, catalog):
    calibration = calibrate_lexical(catalog)
    encoded = {t.public.id: tokens(t.public.statement) for t in catalog.tasks}
    nearest, review = [], []
    for row in rows:
        mine = tokens(row["statement"])
        scores = [
            dict(training_id=row["id"], task_id=tid, similarity=similarity(mine, other))
            for tid, other in encoded.items()
        ]
        scores.sort(key=lambda p: (-p["similarity"], p["task_id"]))
        nearest.append(scores[0])
        review.extend(p for p in scores if p["similarity"] >= calibration["review_at"])
    return dict(
        calibration=calibration,
        nearest=nearest,
        review_pairs=review,
        status="review_required" if review else "no_flags_in_lexical_scope",
    )
