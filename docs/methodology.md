# Research methodology

## Question and scope

Which disputed points in published Hong Kong medical claims cases suggest practical changes to assessment or decision communication?

Screen the complete Case Review sections of the ICB 2023–2024 and 2024–2025 annual reports. Their publication years are 2024 and 2025. Each published case is one observation. Include all cases labeled Hospitalization or Medical and exclude other policy types, including the distinct Hospital Income category. The sections contain 16 cases each. Six per volume met the inclusion criterion, for 12 of 32 screened cases. The casebook contains panel decisions and one case resolved through a revised insurer decision.

Publication year and complaint receipt year measure different things. The ICB casebook describes historical disputes selected for publication. It overrepresents disputes with a formal review and offers sparse evidence about claim submission, missing documents and processing time. It supports identifying patterns and pilot hypotheses. Market incidence, causal effects, insurer rankings and individual insurer performance require a different dataset.

## Evidence and processing

1. Record the official URL, publication date precision and verification date in [sources.csv](../data/sources.csv).
2. Store original project paraphrases of the dispute and outcome in [case_extracts.csv](../data/raw/case_extracts.csv), with volume, official case number and PDF page. The summaries omit names, identifiers and unnecessary health details.
3. Apply the [coding rules](coding_rules.md) once per case. Keep the manual coding input separately in [case_codes.csv](../data/raw/case_codes.csv). Read the linked pages for boundary decisions. A second independent coder and agreement measurement are possible extensions.
4. Validate required fields, unique case keys, complete coding links, allowed categories and official values before rendering. Retain every valid observation and reject duplicate keys with an explicit error.
5. Count distinct cases by stage and cause, and reconcile all margins to the sample size. Write a single metrics snapshot and use it to render the evidence workbook and slide deck.

A recent discovery pass modeled on the [last30days-skill workflow](https://github.com/mvanhorn/last30days-skill) covered 10 November to 9 December 2026 inclusive. Queries in English and Traditional Chinese looked for first-person Hong Kong medical claim experiences, especially a denial or wait-time issue. The accessible results reviewed were mostly commercial guides or outside the time window. The published case dataset contains official material only. The reporting code runs on the frozen files with no API credentials. The [Anthropic document skills](https://github.com/anthropics/skills) inform the division between a traceable workbook and a management briefing.

## Measures and denominators

| Measure | Definition |
| --- | --- |
| Cases by stage or cause | Count of included cases assigned that primary code. |
| Sample share | Count of cases with the code divided by all 12 included cases. Zero means no primary code in the included sample for that row. |
| Stage by cause | Count of a unique case at the intersection of its one primary stage and one primary cause. |
| IA complaints received | All categories in the published calendar-year totals. IA's claims-category shares are published whole percentages. Multiplying those percentages by the total would yield an estimate, so reconstructed counts are omitted. |
| ICB claim complaints closed | Closed claim-related complaints in the stated calendar year. The 2024 medical subtotal is also provided in the official context. |
| Pilot assessment completeness | Number of reviewed assessments with a policy clause, evidence list and rationale recorded, divided by the number of assessments audited. |
| Pilot notice comprehension | Number of tested notices whose readers identify both the decision rationale and review route, divided by the notices tested. |

Keep official agency denominators separate. The pilot is a proposal with outcomes to measure. The deck and workbook report results for the evidence sample and the published official statistics only.

## Primary sources

- ICB case reviews and the 2024 closed-claim context. [Annual Report 2023–2024](https://www.icb.org.hk/files/ar_2023_24.pdf) · [Annual Report 2024–2025](https://www.icb.org.hk/files/ar_2024_25.pdf)
- Official calendar-year context. [IA Conduct in Focus Issue 12](https://www.ia.org.hk/en/infocenter/files/Conduct_in_Focus_12th_Issue_March_2026_eng.pdf#page=3) · [ICB 2025 case-review release](https://icb.org.hk/en/mediarelease_20260414.html)
- Guidance that informs the proposed pilot. [IA handling of medical insurance claims](https://www.ia.org.hk/en/legislative_framework/Conduct_in_Focus_Issue_07_%28Special_Supplement_02%29.html)
