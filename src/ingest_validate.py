"""Read and validate the frozen source data and manual case codes."""

import csv
import re
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

STAGES = (
    "Coverage understanding",
    "Claim submission",
    "Document follow-up",
    "Assessment and updates",
    "Decision and review",
)
CAUSES = (
    "Benefit calculation",
    "Disclosure and history",
    "Medical necessity",
    "Treatment exclusion",
)
OUTCOMES = (
    "Insurer position upheld",
    "Additional payment directed",
    "Insurer revised decision",
)
OFFICIAL_METRICS = (
    "IA complaints received",
    "IA claims share published pct",
    "ICB claim complaints closed",
    "ICB medical claim complaints closed",
)


class ValidationError(ValueError):
    """A source row requires correction before publication."""


def read_csv(path: Path, columns: tuple[str, ...], optional: tuple[str, ...] = ()):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != list(columns):
            raise ValidationError(f"{path.name}: expected columns {', '.join(columns)}")
        rows = []
        for line, row in enumerate(reader, start=2):
            if None in row or any(value is None for value in row.values()):
                raise ValidationError(f"{path.name}:{line}: wrong number of fields")
            values = {key: value.strip() for key, value in row.items()}
            missing = [key for key in columns if key not in optional and not values[key]]
            if missing:
                raise ValidationError(f"{path.name}:{line}: missing {', '.join(missing)}")
            rows.append(values)
    if not rows:
        raise ValidationError(f"{path.name}: expected at least one record")
    return rows


def unique_index(rows, columns, table_name):
    index = {}
    for row in rows:
        key = tuple(row[column] for column in columns)
        if key in index:
            raise ValidationError(f"{table_name}: duplicate key {' / '.join(key)}")
        index[key] = row
    return index


def source_link(source, pdf_page):
    return f"{source['url']}#page={pdf_page}" if pdf_page else source["url"]


def load_inputs(data_dir: Path):
    raw = data_dir / "raw"
    sources = read_csv(data_dir / "sources.csv", (
        "source_id", "publisher", "title", "url", "published", "checked_on",
    ))
    source_index = {
        key[0]: value
        for key, value in unique_index(sources, ("source_id",), "sources").items()
    }
    for source in sources:
        url = urlsplit(source["url"])
        if url.scheme != "https" or not url.hostname or url.fragment:
            raise ValidationError(f"{source['source_id']}: expected an HTTPS source URL")
        try:
            checked = date.fromisoformat(source["checked_on"])
            published = source["published"]
            if re.fullmatch(r"\d{4}(-\d{2}){0,2}", published) is None:
                raise ValueError(published)
            minimum_iso_date = published + {4: "-01-01", 7: "-01", 10: ""}[len(published)]
            if date.fromisoformat(minimum_iso_date) > checked:
                raise ValueError("checked before publication")
        except ValueError as exc:
            raise ValidationError(f"{source['source_id']}: invalid source dates") from exc

    extracts = read_csv(raw / "case_extracts.csv", (
        "case_id", "source_id", "pdf_page", "source_case", "policy_type",
        "dispute_note", "resolution_note",
    ))
    codes = read_csv(raw / "case_codes.csv", ("case_id", "stage", "cause", "outcome"))
    extract_index = unique_index(extracts, ("case_id",), "case extracts")
    code_index = unique_index(codes, ("case_id",), "case codes")
    unique_index(extracts, ("source_id", "source_case"), "case source references")
    if extract_index.keys() != code_index.keys():
        missing = sorted(key[0] for key in extract_index.keys() - code_index.keys())
        extra = sorted(key[0] for key in code_index.keys() - extract_index.keys())
        raise ValidationError(f"case codes: missing IDs {missing}, unknown IDs {extra}")

    cases = []
    for key, extract in sorted(extract_index.items()):
        code = code_index[key]
        source = source_index.get(extract["source_id"])
        if source is None:
            raise ValidationError(f"{key[0]}: unknown source")
        if extract["policy_type"] not in ("Hospitalization", "Medical"):
            raise ValidationError(f"{key[0]}: policy type outside cohort")
        if not extract["pdf_page"].isascii() or not extract["pdf_page"].isdecimal() or int(extract["pdf_page"]) < 1:
            raise ValidationError(f"{key[0]}: invalid PDF page")
        for field, allowed in (("stage", STAGES), ("cause", CAUSES), ("outcome", OUTCOMES)):
            if code[field] not in allowed:
                raise ValidationError(f"{key[0]}: invalid {field} {code[field]!r}")
        cases.append({
            **extract, **code,
            "publication_year": int(source["published"][:4]),
            "pdf_page": int(extract["pdf_page"]),
            "source_url": source_link(source, extract["pdf_page"]),
        })

    stats = read_csv(raw / "official_statistics.csv", (
        "year", "metric", "value", "source_id", "pdf_page",
    ), optional=("pdf_page",))
    unique_index(stats, ("year", "metric"), "official statistics")
    for row in stats:
        key = f"{row['year']} {row['metric']}"
        source = source_index.get(row["source_id"])
        if source is None or row["metric"] not in OFFICIAL_METRICS:
            raise ValidationError(f"{key}: unknown metric or source")
        if not re.fullmatch(r"\d{4}", row["year"]) or not re.fullmatch(r"[0-9]+", row["value"]):
            raise ValidationError(f"{key}: invalid year or value")
        if row["pdf_page"] and not re.fullmatch(r"[1-9][0-9]*", row["pdf_page"]):
            raise ValidationError(f"{key}: invalid PDF page")
        row["year"], row["value"] = int(row["year"]), int(row["value"])
        if row["metric"].endswith("pct") and row["value"] > 100:
            raise ValidationError(f"{key}: share outside 0–100")
        row["source_url"] = source_link(source, row["pdf_page"])
    stats.sort(key=lambda row: (row["year"], row["metric"]))
    return cases, stats, sources
