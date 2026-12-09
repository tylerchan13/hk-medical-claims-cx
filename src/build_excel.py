"""Write the evidence workbook with linked calculations and editable charts."""


import xlsxwriter

FONT = "Helvetica Neue"
NAVY = "#233B50"
BLUE = "#336B87"
PALE = "#EDF4F8"
TEXT = "#213748"
GRAY = "#536978"


def build_excel(path, cases, stats, metrics):
    with xlsxwriter.Workbook(path, {"strings_to_formulas": False, "strings_to_urls": False}) as book:
        book.set_properties({"title": "Hong Kong Medical Claims CX Analysis"})
        formats = {
            "title": book.add_format({"font_name": FONT, "font_size": 14, "bold": True,
                                      "font_color": NAVY, "bottom": 1, "bottom_color": "#B8CDD9"}),
            "note": book.add_format({"font_name": FONT, "font_size": 10, "italic": True,
                                     "font_color": GRAY, "text_wrap": True, "valign": "vcenter"}),
            "head": book.add_format({"font_name": FONT, "font_size": 10, "bold": True,
                                     "font_color": "#FFFFFF", "bg_color": NAVY,
                                     "align": "center", "text_wrap": True, "valign": "vcenter"}),
            "body": book.add_format({"font_name": FONT, "font_size": 10, "font_color": TEXT,
                                     "text_wrap": True, "valign": "vcenter"}),
            "count": book.add_format({"font_name": FONT, "font_size": 10, "font_color": TEXT,
                                      "num_format": "#,##0", "valign": "vcenter"}),
            "pct": book.add_format({"font_name": FONT, "font_size": 10, "font_color": TEXT,
                                    "num_format": "0.0%", "valign": "vcenter"}),
            "source": book.add_format({"font_name": FONT, "font_size": 10, "font_color": BLUE,
                                       "underline": True, "valign": "vcenter"}),
            "flag": book.add_format({"font_name": FONT, "font_size": 10, "font_color": "#9C2929",
                                     "bg_color": "#FBEAEA"}),
            "section": book.add_format({"font_name": FONT, "font_size": 10, "bold": True,
                                        "bg_color": PALE, "font_color": NAVY, "valign": "vcenter"}),
        }

        def sheet(name, title, widths):
            page = book.add_worksheet(name)
            page.hide_gridlines(2)
            page.set_default_row(14)
            page.set_landscape()
            page.set_margins(0.25, 0.25, 0.25, 0.25)
            page.fit_to_pages(1, 0)
            page.set_column(0, 0, 2.83)
            for col, width in enumerate(widths, start=1):
                page.set_column(col, col, width)
                page.write_blank(1, col, None, formats["title"])
            page.set_row(1, 22)
            page.write(1, 1, title, formats["title"])
            page.write(2, 1, name, formats["note"])
            return page

        def header(page, row, labels):
            page.write_row(row, 1, labels, formats["head"])
            page.set_row(row, 28)

        overview = sheet("Overview", "Hong Kong Medical Claims CX", [26, 14, 13, 4, 14, 14, 14, 14, 14, 12])
        evidence = sheet("Case Evidence", "Published medical claims case evidence",
                         [13, 12, 19, 24, 23, 25, 61, 65, 18, 10])
        journey = sheet("Journey", "Primary journey stage by dispute cause", [27, 18, 18, 18, 18, 12, 12])
        reference = sheet("Official Statistics", "Official complaint statistics", [12, 41, 15, 18, 12])
        checks = sheet("Checks", "Evidence and report checks", [36, 14, 14, 17])

        header(evidence, 5, ["Case ID", "Published year", "Policy type", "Primary stage", "Primary cause",
                             "Resolution", "Dispute summary", "Resolution summary", "Official source", "PDF page"])
        evidence.freeze_panes(6, 2)
        evidence.autofilter(5, 1, 5 + len(cases), 10)
        for row, case in enumerate(cases, 6):
            evidence.set_row(row, 36)
            evidence.write_row(row, 1, [case["case_id"], case["publication_year"], case["policy_type"],
                                        case["stage"], case["cause"], case["outcome"],
                                        case["dispute_note"], case["resolution_note"]], formats["body"])
            evidence.write_url(row, 9, case["source_url"], formats["source"], case["source_id"])
            evidence.write_number(row, 10, case["pdf_page"], formats["count"])

        official_rows = {}
        header(reference, 5, ["Year", "Published measure", "Value", "Official source", "PDF page"])
        reference.freeze_panes(6, 2)
        reference.autofilter(5, 1, 5 + len(stats), 5)
        for row, statistic in enumerate(stats, 6):
            year, metric, value = statistic["year"], statistic["metric"], statistic["value"]
            official_rows[year, metric] = row + 1
            reference.write_row(row, 1, [year, metric], formats["body"])
            percentage = metric.endswith("pct")
            reference.write_number(row, 3, value / 100 if percentage else value,
                                   formats["pct" if percentage else "count"])
            reference.write_url(row, 4, statistic["source_url"], formats["source"], statistic["source_id"])
            if statistic["pdf_page"]:
                reference.write_number(row, 5, int(statistic["pdf_page"]), formats["count"])
        reference.merge_range("B16:F17", "IA received and ICB closed measures use different populations. "
                              "The IA publishes claim shares rounded to whole percentages.", formats["note"])

        causes = list(metrics["causes"])
        stage_end = 6 + len(metrics["stages"])
        n = metrics["case_count"]
        header(journey, 5, ["Journey stage", *causes, "Cases", "Share"])
        for row, (stage, count) in enumerate(metrics["stages"].items(), 6):
            journey.write(row, 1, stage, formats["body"])
            for col, cause in enumerate(causes, 2):
                letter = "CDEF"[col - 2]
                max_row = 6 + n
                journey.write_formula(
                    row, col, f'=COUNTIFS(\'Case Evidence\'!$E$7:$E${max_row},$B{row + 1},'
                    f'\'Case Evidence\'!$F$7:$F${max_row},{letter}$6)', formats["count"],
                    metrics["stage_by_cause"][stage][cause],
                )
            journey.write_formula(row, 6, f"=SUM(C{row + 1}:F{row + 1})", formats["count"], count)
            journey.write_formula(row, 7, f'=IFERROR(G{row + 1}/$G${stage_end + 1},"n.a.")',
                                  formats["pct"], count / n)
        journey.write(stage_end, 1, "Total cases", formats["section"])
        for col, cause in enumerate(causes, 2):
            letter = "CDEF"[col - 2]
            journey.write_formula(stage_end, col, f"=SUM({letter}7:{letter}{stage_end})",
                                  formats["count"], metrics["causes"][cause])
        journey.write_formula(stage_end, 6, f"=SUM(G7:G{stage_end})", formats["count"], n)
        journey.write_formula(stage_end, 7, f"=SUM(H7:H{stage_end})", formats["pct"], 1)
        journey.merge_range("B14:H15", "One primary journey stage and cause per published case. "
                            "A zero describes the casebook sample only.", formats["note"])

        header(overview, 5, ["Published cases", "Cases", ""])
        overview.write(6, 1, "Cases coded", formats["body"])
        overview.write_formula(6, 2, f"=Journey!G{stage_end + 1}", formats["count"], n)
        header(overview, 9, ["Official context", 2024, 2025])
        context_rows = ("IA complaints received", "IA claims share published pct", "ICB claim complaints closed")
        for row, metric in enumerate(context_rows, 10):
            overview.set_row(row, 29)
            overview.write(row, 1, metric.replace(" published pct", ""), formats["body"])
            percentage = metric.endswith("pct")
            for col, year in enumerate((2024, 2025), 2):
                value = metrics["official"][str(year)][metric]
                overview.write_formula(row, col, f"='Official Statistics'!D{official_rows[year, metric]}",
                                       formats["pct" if percentage else "count"], value / 100 if percentage else value)
        overview.merge_range("B15:D18", "The casebook sample describes selected published disputes. "
                             "The official context describes wider complaint volumes.", formats["note"])
        chart = book.add_chart({"type": "bar"})
        chart.add_series({
            "categories": ["Journey", 6, 1, stage_end - 1, 1],
            "values": ["Journey", 6, 6, stage_end - 1, 6],
            "fill": {"color": BLUE}, "border": {"none": True},
            "data_labels": {"value": True, "font": {"name": FONT, "size": 10}},
        })
        chart.set_title({"name": "Cases by primary stage", "name_font": {"name": FONT, "size": 12}})
        chart.set_legend({"none": True})
        chart.set_y_axis({"reverse": True, "num_font": {"name": FONT, "size": 10}})
        chart.set_x_axis({"min": 0, "major_gridlines": {"visible": False}, "major_unit": 1,
                          "num_font": {"name": FONT, "size": 10}})
        chart.set_chartarea({"border": {"none": True}})
        chart.set_size({"width": 560, "height": 245})
        overview.insert_chart("F6", chart)
        overview.print_area("B2:K20")

        header(checks, 5, ["Check", "Observed", "Expected", "Result"])
        for row, check in enumerate(metrics["checks"], 6):
            checks.write(row, 1, check["check"], formats["body"])
            checks.write_number(row, 2, check["observed"], formats["count"])
            checks.write_number(row, 3, check["expected"], formats["count"])
            checks.write_formula(row, 4, f'=IF(C{row + 1}=D{row + 1},"Match","Review")',
                                 formats["body"], "Match" if check["observed"] == check["expected"] else "Review")
        checks.conditional_format(6, 4, 5 + len(metrics["checks"]), 4,
                                  {"type": "text", "criteria": "containing", "value": "Review", "format": formats["flag"]})
