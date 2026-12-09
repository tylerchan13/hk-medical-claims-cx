# Data dictionary

CSV files use UTF-8 and one row per declared key. Spaces are trimmed during ingestion. An empty value is allowed only where specified.

| File | Grain and key | Fields |
| --- | --- | --- |
| `sources.csv` | One public source per `source_id` | `source_id`, `publisher`, `title` are text. `url` is a canonical HTTPS URL without a page fragment. `published` is ISO year, year-month, or full date at known precision. `checked_on` is an ISO date. |
| `raw/case_extracts.csv` | One published case per `case_id`. Pair `source_id,source_case` is also unique. | `case_id` is a string made of publication year and official case number. `source_id` references `sources.csv`. `pdf_page` is a positive PDF viewer page, which can differ from the printed page. `source_case` preserves the two-character official number. `policy_type` is Hospitalization or Medical. `dispute_note` and `resolution_note` are project paraphrases. |
| `raw/case_codes.csv` | One reviewed primary coding record per `case_id` | `case_id` is required for every extract. `stage`, `cause` and `outcome` use the exact enumerations in the [coding rules](../docs/coding_rules.md). |
| `raw/official_statistics.csv` | One measure per `year,metric` | `year` is a four-digit calendar year. `metric` is one of IA complaints received, IA claims share published pct, ICB claim complaints closed, or ICB medical claim complaints closed. `value` is a nonnegative integer in cases or whole percentage points. `source_id` references `sources.csv`. `pdf_page` is a positive integer for a PDF and can be blank for an HTML source. |
| `processed/coded_cases.csv` | One validated case per `case_id` | Joins the source extract and manual codes. `publication_year` is an integer parsed from the source's publication date. `source_url` resolves to the official page anchor. |
| `processed/metrics.json` | One generated snapshot | Counts by publication year, stage, cause and outcome. Includes a complete stage-by-cause matrix, official values keyed by year and metric, and reconciliation counts. |
