"""Build the six-slide executive brief from the same metrics as Excel."""

from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

FONT = "Arial"
INK = "183148"
MUTED = "4B6474"
TEAL = "007C79"
PALE = "EDF5F5"
WHITE = "FFFFFF"
LINE = "C6D8DC"


def color(hex_value):
    return RGBColor.from_string(hex_value)


def text(slide, value, x, y, w, h, size=17, fill=INK, bold=False,
         name="Text", align=PP_ALIGN.LEFT):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    box.name = name
    frame = box.text_frame
    frame.word_wrap = True
    frame.vertical_anchor = MSO_ANCHOR.TOP
    frame.margin_left = frame.margin_right = frame.margin_top = frame.margin_bottom = 0
    for index, line in enumerate(value.split("\n")):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        paragraph.alignment = align
        run = paragraph.add_run()
        run.text = line
        run.font.name = FONT
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.color.rgb = color(fill)
    return box


def rect(slide, x, y, w, h, fill):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = color(fill)
    shape.line.fill.background()
    shape._element.remove(shape._element.find(qn("p:style")))
    return shape


def body(deck, title, subtitle, number, footer):
    slide = deck.slides.add_slide(deck.slide_layouts[6])
    text(slide, title, 0.72, 0.52, 11.95, 0.58, 32, bold=True, name="Title")
    text(slide, subtitle, 0.74, 1.23, 11.75, 0.55, 16, MUTED, name="Subtitle")
    rect(slide, 0.74, 6.96, 11.84, 0.013, LINE)
    text(slide, footer, 0.74, 7.03, 11.35, 0.31, 9, MUTED)
    text(slide, str(number), 12.08, 7.03, 0.48, 0.28, 9, MUTED, align=PP_ALIGN.RIGHT)
    return slide


def notes(slide, message):
    slide.notes_slide.notes_text_frame.text = message


def chart(slide, labels, numbers, x, y, w, h, label):
    dataset = CategoryChartData()
    dataset.categories = labels
    dataset.add_series(label, numbers)
    obj = slide.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED, Inches(x), Inches(y),
                                 Inches(w), Inches(h), dataset)
    obj.name = label
    obj.chart.has_title = False
    plot = obj.chart.plots[0]
    plot.gap_width = 57
    plot.has_data_labels = True
    plot.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
    plot.data_labels.number_format = "0"
    plot.data_labels.font.name = FONT
    plot.data_labels.font.size = Pt(13)
    series = obj.chart.series[0]
    series.format.fill.solid()
    series.format.fill.fore_color.rgb = color(TEAL)
    series.format.line.fill.background()
    axis = obj.chart.category_axis
    axis.reverse_order = True
    axis.tick_labels.font.name = FONT
    axis.tick_labels.font.size = Pt(13)
    values = obj.chart.value_axis
    values.minimum_scale = 0
    values.maximum_scale = max(numbers, default=0) + 2
    values.major_unit = 1
    values.visible = False
    values.has_major_gridlines = False
    return obj


def build_pptx(path, metrics, cases, sources):
    deck = Presentation()
    deck.slide_width = Inches(13.333)
    deck.slide_height = Inches(7.5)
    deck.core_properties.title = "Hong Kong Medical Claims CX Analysis"
    deck.core_properties.subject = "Independent portfolio research and reporting workflow"
    n, stages, causes = metrics["case_count"], metrics["stages"], metrics["causes"]
    assessment = stages["Assessment and updates"]
    decisions = stages["Decision and review"]
    by_year = metrics["official"]
    references = {source["source_id"]: source["url"] for source in sources}
    case_sources = list(dict.fromkeys(case["source_id"] for case in cases))

    slide = deck.slides.add_slide(deck.slide_layouts[6])
    rect(slide, 0, 0, 13.334, 7.5, INK)
    rect(slide, 9.14, 0, 4.194, 7.5, "0C565B")
    text(slide, "INDEPENDENT PORTFOLIO STUDY", 0.75, 0.83, 7.8, 0.35, 14, "A9D6D3", bold=True)
    text(slide, "Hong Kong\nMedical Claims\nCX Analysis", 0.74, 1.55, 8.05, 3.23, 48, WHITE,
         bold=True, name="Title")
    text(slide, "Where disputes surface and what a claims team could test", 0.78, 5.35, 7.83, 0.65,
         18, "C3DFE0", name="Subtitle")
    text(slide, f"{n}", 9.67, 2.15, 2.92, 1.25, 66, WHITE, bold=True, name="Coded cases")
    text(slide, "Published dispute cases", 9.71, 3.39, 2.83, 0.83, 20, WHITE, bold=True)
    years = list(metrics["publications"])
    period = years[0] if len(years) == 1 else f"{years[0]}–{years[-1]}"
    text(slide, f"Casebook publication years\n{period}", 9.71, 4.72, 2.96, 0.83, 14, "D2E9EA")
    notes(slide, "\n".join(references[s] for s in case_sources))

    slide = body(deck, "Where the published disputes surfaced",
                 f"One primary stage for each of the {n} published medical and hospitalization cases",
                 2, "Source: Insurance Complaints Bureau annual reports. Casebook sample.")
    for x, count, name, explanation in [
        (0.74, assessment, "Assessment and updates",
         "The disputed judgment involved clinical necessity, treatment evidence or a connection to prior medical history."),
        (4.79, decisions, "Decision and review",
         "The disputed decision involved a benefit limit, fee adjustment or the application of an exclusion at settlement."),
        (8.84, stages["Coverage understanding"], "Coverage understanding",
         "The stated disclosure requirement shaped what the policyholder could reasonably have reported."),
    ]:
        rect(slide, x, 2.13, 3.70, 0.045, LINE)
        text(slide, f"{count} of {n}", x, 2.42, 3.46, 0.88, 40, TEAL, True, name=name)
        text(slide, name, x, 3.38, 3.63, 0.55, 19, INK, True, name="Panel heading")
        text(slide, explanation, x, 4.04, 3.51, 1.63, 16, MUTED)
    text(slide, "Pilot a structured evidence review and a clearer decision explanation.", 0.74, 6.32,
         11.84, 0.43, 17, INK, True)
    notes(slide, "\n".join(references[s] for s in case_sources)
          + "\nStages describe the documented point of dispute. Cases were selected for publication by ICB.")

    slide = body(deck, "The sources cover different complaint populations",
                 "Calendar-year regulator statistics provide context for the published case sample",
                 3, "Sources: IA, Conduct in Focus, Issue 12, p. 2. ICB annual report and 2025 release.")
    text(slide, "Complaints received by the Insurance Authority", 0.74, 2.02, 6.1, 0.59,
         21, bold=True, name="Panel heading")
    text(slide, "Claim complaints closed by ICB", 7.36, 2.02, 5.22, 0.59,
         21, bold=True, name="Panel heading")
    for col, year in enumerate(("2024", "2025")):
        values = by_year[year]
        for x, metric in [(0.75 + col * 3.14, "IA complaints received"),
                          (7.36 + col * 2.66, "ICB claim complaints closed")]:
            text(slide, year, x, 2.94, 2.24, 0.37, 16, MUTED)
            text(slide, f"{values[metric]:,}", x, 3.38, 2.23, 0.85, 39, TEAL, True, name=f"{metric} {year}")
        share = values["IA claims share published pct"]
        text(slide, f"{share}% claims category", 0.75 + col * 3.14, 4.39, 2.83, 0.52, 15,
             MUTED, name=f"IA claims share {year}")
    text(slide, "The IA counts complaints received across categories. ICB counts closed claim-related disputes.",
         0.74, 5.62, 5.91, 0.95, 16, MUTED)
    text(slide, f"The {n} published reviews form a selected casebook sample for qualitative analysis.",
         7.36, 5.62, 4.94, 0.95, 16, MUTED)
    notes(slide, references["IA-2026-STATS"] + "#page=3\n" + references["ICB-2025"]
          + "#page=22\n" + references["ICB-2026-RELEASE"])

    slide = body(deck, "Most disputes concerned assessment or decisions",
                 "Each case appears once per chart. Counts describe the published case sample.",
                 4, "Source: Analyst coding of ICB case reviews. Case Evidence in the accompanying workbook.")
    text(slide, "Stage where the dispute surfaced", 0.75, 1.94, 6.08, 0.48,
         19, bold=True, name="Panel heading")
    text(slide, "Primary cause cited in the dispute", 7.03, 1.94, 5.57, 0.48,
         19, bold=True, name="Panel heading")
    chart(slide, list(stages), list(stages.values()), 0.72, 2.48, 6.12, 3.54, "Cases by stage")
    chart(slide, list(causes), list(causes.values()), 7.00, 2.48, 5.56, 3.54, "Cases by cause")
    text(slide, "Zero coded cases at a stage means the source sample did not document a primary dispute there.",
         0.75, 6.30, 11.78, 0.50, 14, MUTED)
    notes(slide, "\n".join(references[s] for s in case_sources)
          + "\nSee the coding rules for stage definitions and the evidence workbook for case-level rationale.")

    slide = body(deck, "Two changes to test in the claims workflow",
                 "Pair each change with a named owner and a review metric",
                 5, "Source: ICB case reviews and IA guidance on medical insurance claims handling.")
    for x, title, detail, owner, indicator, stage in [
        (0.74, "Make evidence review consistent",
         "Record the disputed policy clause, the missing evidence and the treating clinician’s rationale. "
         "Ask a reviewer to sign off when evidence conflicts.",
         "Claims quality lead", "Complete assessment records / sampled assessments",
         "Assessment and updates"),
        (6.84, "Explain the settlement in plain language",
         "Show the allowed amount, any adjustment, the policy basis and the next step on the same notice. "
         "Ask readers to identify the reason and the review route.",
         "Claims service lead", "Correctly understood notices / tested notices",
         "Decision and review"),
    ]:
        rect(slide, x, 2.12, 5.74, 0.049, TEAL)
        text(slide, title, x, 2.33, 5.63, 0.77, 21, bold=True, name="Panel heading")
        text(slide, detail, x, 3.19, 5.47, 1.53, 17, MUTED)
        text(slide, f"Pilot owner  {owner}", x, 4.90, 5.55, 0.45, 15, bold=True)
        text(slide, indicator, x, 5.44, 5.49, 0.78, 16, TEAL, bold=True)
        ids = [case["case_id"] for case in cases if case["stage"] == stage][:3]
        text(slide, "Case references  " + (", ".join(ids) if ids else "See evidence workbook"),
             x, 6.42, 5.49, 0.36, 11, MUTED)
    notes(slide, references["IA-CLAIMS-GUIDE"] + "\n"
          + "\n".join(case["source_url"] for case in cases if case["stage"] in (
              "Assessment and updates", "Decision and review")))

    slide = body(deck, "Measure clarity and review effort in a pilot",
                 "Proposed measures and comparison design",
                 6, "Independent portfolio study. Evidence, definitions and code accompany this brief.")
    x = 0.74
    for index, (heading, detail) in enumerate([
        ("Establish the baseline", "Record notice comprehension, assessment completeness and time per case "
         "for the standard process."),
        ("Run the pilot", "Apply the two changes to a defined claim cohort. Record outcomes and review minutes "
         "using the same definitions."),
        ("Decide whether to expand", "Compare baseline and pilot results. Review sample size and case mix "
         "before interpreting a change in the measures."),
    ]):
        y = 2.04 + index * 1.39
        text(slide, str(index + 1).zfill(2), x, y, 0.53, 0.47, 18, TEAL, True)
        text(slide, heading, x + 0.67, y, 5.62, 0.42, 19, bold=True, name="Panel heading")
        text(slide, detail, x + 0.67, y + 0.46, 5.34, 0.74, 15, MUTED)
    rect(slide, 7.41, 2.07, 5.13, 4.07, PALE)
    text(slide, "Reproduce the evidence report", 7.67, 2.43, 4.63, 0.63,
         21, bold=True, name="Panel heading")
    text(slide, "1. Validate case IDs, labels and source references.\n"
         "2. Calculate and reconcile the case counts.\n"
         "3. Generate the evidence workbook and this briefing.",
         7.67, 3.23, 4.62, 1.92, 17, MUTED)
    text(slide, "Both files use the same metrics snapshot.", 7.67, 5.39, 4.52, 0.41, 14, TEAL, True)
    notes(slide, references["IA-CLAIMS-GUIDE"]
          + "\nThe pilot is a proposal. It has no observed insurer implementation results.")
    deck.save(path)
