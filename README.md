# Hong Kong Medical Claims CX Analysis & Reporting

An independent portfolio project on the Hong Kong medical insurance claims journey. It combines a source-linked case review with an automated reporting workflow that produces an Excel evidence workbook and an English PowerPoint briefing.

**Finding.** Assessment was the primary point of dispute in **6 of 12** published cases. Settlement decisions and reviews accounted for **5 of 12**. The sample suggests testing a more structured evidence review and clearer settlement notices. It describes the published casebook cohort.

| Artifact | What it contains |
| --- | --- |
| [Excel evidence workbook](reports/hk_medical_claims_cx_report.xlsx?raw=true) | Twelve linked case records, official context, journey-by-cause calculations, an editable chart and reconciliation checks |
| [Six-slide executive briefing](reports/hk_medical_claims_cx_deck.pptx?raw=true) | Findings, source context, editable charts and two proposed operational pilots |
| [Methods](docs/methodology.md) and [coding rules](docs/coding_rules.md) | Cohort selection, limitations, denominator definitions and coding boundaries |
| [Metrics snapshot](data/processed/metrics.json) | Shared inputs for the workbook and management brief |

![Executive briefing preview](reports/previews/briefing.png)

[Workbook overview preview](reports/previews/workbook.png)

## Proposed operational pilots

| Change | Pilot owner | Measure |
| --- | --- | --- |
| Standardize the evidence checklist for disputed assessments | Claims quality lead | Complete assessment records per reviewed assessment |
| Explain adjustments and review routes in settlement notices | Claims service lead | Correctly understood notices per tested notice |

Set the baseline on a defined pilot cohort and track review time alongside both measures. The proposals follow the case evidence and the [IA claims handling guidance](https://www.ia.org.hk/en/legislative_framework/Conduct_in_Focus_Issue_07_%28Special_Supplement_02%29.html).

## Reproduce the reports

Use Python 3.10 or later from the repository root.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install '.[test]'
python -m src.run_pipeline
python -m pytest -q
```

The pipeline joins frozen case extracts to manual codes, validates fields and references, calculates the metrics, then generates both reports. The CI workflow runs the tests and independently regenerates the reports in a temporary directory. Tests read the saved workbook and PowerPoint chart values to check that they match the same snapshot.

`data/raw/` contains transcribed official statistics and original case paraphrases. `data/processed/` contains the reproducible output. `src/` covers validation, analysis and file generation. `reports/` holds the release artifacts. See the [data dictionary](data/data_dictionary.md) for the schema.

## Sources and reuse

Sources are recorded in [sources.csv](data/sources.csv), with direct page links in the case table. The published cases are drawn from two [ICB annual reports](https://www.icb.org.hk/en/annual_report.html). Official annual context comes from [IA Conduct in Focus](https://www.ia.org.hk/en/infocenter/files/Conduct_in_Focus_12th_Issue_March_2026_eng.pdf#page=3) and the [ICB 2025 case review release](https://icb.org.hk/en/mediarelease_20260414.html).

The [MIT license](LICENSE) covers the project code and original documentation. Third-party source materials retain their respective rights.
