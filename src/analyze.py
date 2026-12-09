"""Calculate case distributions and reconcile the report metrics."""

from collections import Counter

from .ingest_validate import CAUSES, OUTCOMES, STAGES, ValidationError


def analyze(cases, stats):
    stage_counts = Counter(case["stage"] for case in cases)
    cause_counts = Counter(case["cause"] for case in cases)
    outcomes = Counter(case["outcome"] for case in cases)
    matrix = Counter((case["stage"], case["cause"]) for case in cases)
    publications = Counter(case["publication_year"] for case in cases)
    official = {(row["year"], row["metric"]): row["value"] for row in stats}

    for year in (2024, 2025):
        for metric in ("IA complaints received", "IA claims share published pct", "ICB claim complaints closed"):
            if (year, metric) not in official:
                raise ValidationError(f"official statistics: missing {year} {metric}")
    total = len(cases)
    checks = [
        ("Unique case IDs", len({case["case_id"] for case in cases}), total),
        ("Stage totals", sum(stage_counts.values()), total),
        ("Cause totals", sum(cause_counts.values()), total),
        ("Outcome totals", sum(outcomes.values()), total),
        ("Journey matrix cells", sum(matrix.values()), total),
        ("Publication year totals", sum(publications.values()), total),
        ("Case source links", sum(bool(case["source_url"]) for case in cases), total),
    ]
    for year in (2024, 2025):
        medical = official.get((year, "ICB medical claim complaints closed"))
        if medical is not None and medical > official[year, "ICB claim complaints closed"]:
            raise ValidationError(f"{year}: medical complaint count exceeds all ICB claim closures")
    if any(observed != expected for _, observed, expected in checks):
        raise ValidationError("case reconciliation failed")

    return {
        "case_count": total,
        "publications": {str(year): count for year, count in sorted(publications.items())},
        "stages": {stage: stage_counts[stage] for stage in STAGES},
        "causes": {cause: cause_counts[cause] for cause in CAUSES},
        "outcomes": {outcome: outcomes[outcome] for outcome in OUTCOMES},
        "stage_by_cause": {
            stage: {cause: matrix[stage, cause] for cause in CAUSES}
            for stage in STAGES
        },
        "official": {str(year): {
            metric: value for (key_year, metric), value in official.items() if key_year == year
        } for year in sorted({row["year"] for row in stats})},
        "checks": [{"check": name, "observed": seen, "expected": expected}
                   for name, seen, expected in checks],
    }
