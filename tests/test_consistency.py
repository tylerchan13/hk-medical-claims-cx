import json
from pathlib import Path

from openpyxl import load_workbook
from pptx import Presentation

from src.run_pipeline import EXCEL_NAME, PPTX_NAME, run

REPO = Path(__file__).resolve().parents[1]


def assert_reports(reports, metrics):
    ppt = Presentation(reports / PPTX_NAME)
    xlsx = load_workbook(reports / EXCEL_NAME, data_only=True)
    assert len(ppt.slides) == 6
    assert xlsx.sheetnames == ["Overview", "Case Evidence", "Journey", "Official Statistics", "Checks"]
    assert len(xlsx["Overview"]._charts) == 1
    journey = xlsx["Journey"]
    stage_entries = list(metrics["stages"].items())
    causes = list(metrics["causes"])
    stage_values = []
    for row, (stage, count) in enumerate(stage_entries, 7):
        assert journey.cell(row, 2).value == stage
        for col, cause in enumerate(causes, 3):
            assert journey.cell(row, col).value == metrics["stage_by_cause"][stage][cause]
        assert journey.cell(row, 7).value == count
        stage_values.append(count)
    charts = {shape.name: shape.chart for shape in ppt.slides[3].shapes if shape.has_chart}
    assert list(charts["Cases by stage"].series[0].values) == stage_values
    assert list(charts["Cases by cause"].series[0].values) == [
        journey.cell(12, col).value for col in range(3, 7)
    ]
    summary = {shape.name: shape.text for shape in ppt.slides[1].shapes if shape.has_text_frame}
    assert summary["Assessment and updates"] == f"{stage_values[3]} of {xlsx['Overview']['C7'].value}"
    assert summary["Decision and review"] == f"{stage_values[4]} of {metrics['case_count']}"

    context = {shape.name: shape.text for shape in ppt.slides[2].shapes if shape.has_text_frame}
    for col, year in enumerate(("2024", "2025"), 3):
        for row, measure in ((11, "IA complaints received"), (13, "ICB claim complaints closed")):
            value = xlsx["Overview"].cell(row, col).value
            assert value == metrics["official"][year][measure]
            assert context[f"{measure} {year}"] == f"{value:,}"
        assert context[f"IA claims share {year}"] == (
            f"{xlsx['Overview'].cell(12, col).value:.0%} claims category"
        )

    for row in range(7, 7 + metrics["case_count"]):
        sheet = xlsx["Case Evidence"]
        link = sheet.cell(row, 10).hyperlink
        assert link.target.startswith("https://www.icb.org.hk/files/")
        assert link.location == f"page={sheet.cell(row, 11).value}"
    for row in range(7, 7 + len(metrics["checks"])):
        assert xlsx["Checks"].cell(row, 5).value == "Match"
    assert all(cell.data_type != "e" for sheet in xlsx for row in sheet for cell in row)


def test_checked_in_snapshot_and_reports_match():
    metrics = json.loads((REPO / "data/processed/metrics.json").read_text())
    assert_reports(REPO / "reports", metrics)


def test_pipeline_regenerates_and_checks_both_formats(tmp_path):
    reports, processed = tmp_path / "reports", tmp_path / "processed"
    result = run(REPO / "data", reports, processed)
    for name in ("coded_cases.csv", "metrics.json"):
        assert (processed / name).read_bytes() == (REPO / "data/processed" / name).read_bytes()
    assert_reports(reports, result)
