"""The student's hand labels for rubric v2: a blind Excel sheet and its check.

`make hand-sheet`  -> data/judge_v2_hand_labels.xlsx: the 30 calibration sets
    the second judge scored (results/judge/calibration/second_judge_key.csv),
    in the same order, with rubric v2 beside them. The sheet never says which
    model made a list or what any judge scored. A sheet that already holds
    scores is never overwritten.
`make hand-agree`  -> results/judge/calibration/hand_agreement.csv: the hand
    scores against the LLM judge (Gemini) and against the second judge.

The set is scored, not each wine: that is the score the thesis reports.
"""
import logging
import sys

import pandas as pd
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.properties import PageSetupProperties

from sensoryrec.config import load_config, repo_path
from sensoryrec.judge import agreement

log = logging.getLogger(__name__)
SCORES = ["relevance", "query_fit", "price_fit"]
HEADERS = ["Case", "Request", "Wine", "What it is", "Tasting note",
           "Relevance", "Query fit", "Price fit", "Your note (optional)"]
WIDTHS = [6, 32, 6, 26, 62, 11, 11, 11, 26]
FIRST_SCORE_COLUMN = HEADERS.index("Relevance") + 1

# Shown in Excel when a score cell is selected (Excel allows 255 characters).
PROMPTS = {
    "relevance": "The right KIND of wine (colour, sparkling or still, sweet or dry)?\n"
                 "5 = most of the wines are good answers\n3 = one or two are\n1 = none is",
    "query_fit": "The OTHER wishes: flavours, body, feel, occasion, country.\n"
                 "5 = most of the wines are good answers\n3 = one or two are\n1 = none is\n"
                 "No other wish stated: 3",
    "price_fit": "Within the stated budget?\n5 = most of the wines are\n3 = one or two are\n"
                 "1 = none is\nn/a = no budget stated, or no price known",
}

# Rubric v2 as the judge received it (config.yaml, judge.calibration.prompt_v2).
RUBRIC = [
    ("Score", "5", "3", "1"),
    ("Relevance\n(the kind of wine)",
     "The kind of wine asked for (colour, sparkling or still, sweet or dry when asked), and nothing "
     "about it contradicts a main wish.",
     "The right broad kind (for example a red when a red was asked), but one main wish is contradicted "
     "(for example dry when sweet was asked).",
     "The wrong kind of wine (for example a white when a red was asked, or a still wine when sparkling "
     "was asked)."),
    ("Query fit\n(the other wishes: flavours, body, feel, occasion, country)",
     "Most of the stated wishes are supported by the information and none is contradicted.",
     "About half of the stated wishes are supported, or one is contradicted. Also use 3 if the request "
     "states no other wish.",
     "None of the stated wishes is supported, or several are contradicted."),
    ("Price fit\n(the budget)",
     "Within the budget (or up to 10% over it).",
     "Between 10% and 50% over the budget, or far below what was asked for a special bottle.",
     "More than double the budget."),
    ("THE SET\n(what you write down)",
     "Most of the 5 wines are good answers.", "One or two are.", "None is."),
]
STEPS = [
    "1. Read the request. Note the kind of wine, the other wishes, and the budget.",
    "2. Rate each of the 5 wines in your head on the three scales in the table.",
    "3. Write one score per scale for the 5 wines TOGETHER (last row of the table). 2 and 4 lie in between.",
    "4. Judge only from what the sheet shows. A wine does not need to match every detail to get a 5.",
    "5. A wish the information cannot confirm counts as half met, not as missed.",
    "6. Price fit: choose n/a if the request states no budget. Do not leave it empty.",
    "7. Move on. Do not go back to change earlier scores, unless you misread a request.",
    "To stay blind, do not open data/judge_v2_second_judge.csv or anything in results/judge/ before you finish.",
]


def build_cases(key, items, sample, wines):
    """One row per wine: case, request, rank, what it is, tasting note.
    The model and the judge's scores are left out, so the sheet is blind."""
    requests = sample.set_index("query_id")["query"]
    rows = []
    for c in key.sort_values("case").itertuples():
        mine = items[(items["query_id"] == c.query_id) & (items["model"] == c.model)].sort_values("rank")
        for item in mine.itertuples():
            w = wines.loc[item.wine_id]
            price = f"${w['price']:.0f}" if pd.notna(w["price"]) else "price unknown"
            rows.append({"case": c.case, "request": requests[c.query_id], "rank": item.rank,
                         "what": f"{w['variety']}\n{w['country']}\n{price}", "note": w["description"]})
    return pd.DataFrame(rows)


def write_sheet(cases, path):
    """The workbook: a "Score here" sheet (one block per case) and the rubric."""
    book = Workbook()
    ws = book.active
    ws.title = "Score here"
    guide = book.create_sheet("Rubric")
    wrap = Alignment(wrap_text=True, vertical="top")
    centre = Alignment(wrap_text=True, vertical="center", horizontal="center")
    head, to_fill = PatternFill("solid", fgColor="7A1F3D"), PatternFill("solid", fgColor="FFF4CC")
    thin, thick = Side(style="thin", color="CCCCCC"), Side(style="medium", color="7A1F3D")

    ws.append(HEADERS)
    for i, width in enumerate(WIDTHS, start=1):
        ws.column_dimensions[ws.cell(1, i).column_letter].width = width
        ws.cell(1, i).fill, ws.cell(1, i).alignment = head, centre
        ws.cell(1, i).font = Font(name="Calibri", bold=True, color="FFFFFF")

    lists = {}
    for s in SCORES:
        options = "1,2,3,4,5,n/a" if s == "price_fit" else "1,2,3,4,5"
        lists[s] = DataValidation(type="list", formula1=f'"{options}"', allow_blank=True,
                                  showErrorMessage=True, showInputMessage=True,
                                  errorTitle="Not a valid score", error=f"Use one of: {options}",
                                  promptTitle=f"{s.replace('_', ' ').capitalize()}: the 5 wines together",
                                  prompt=PROMPTS[s])
        ws.add_data_validation(lists[s])

    row = 2
    for case, block in cases.groupby("case", sort=False):
        first, last = row, row + len(block) - 1
        for w in block.itertuples():
            for col, value in enumerate([None, None, w.rank, w.what, w.note], start=1):
                ws.cell(row, col, value)
            # about 58 characters fit on a line of the note column
            # and 20 in "What it is"; every line must show, the price is the last one
            what_lines = sum(len(line) // 20 + 1 for line in w.what.split("\n"))
            ws.row_dimensions[row].height = 15 * max(what_lines, len(w.note) // 58 + 1)
            row += 1
        ws.cell(first, 1, int(case))
        ws.cell(first, 2, block["request"].iloc[0])
        for r in range(first, last + 1):
            for col in range(1, len(HEADERS) + 1):
                ws.cell(r, col).alignment = centre if col in (1, 3) else wrap
                ws.cell(r, col).border = Border(top=thick if r == first else thin, bottom=thin,
                                                left=thin, right=thin)
        for i, s in enumerate(SCORES):
            cell = ws.cell(first, FIRST_SCORE_COLUMN + i)
            cell.fill, cell.alignment, cell.font = to_fill, centre, Font(name="Calibri", bold=True, size=14)
            lists[s].add(cell)
        ws.cell(first, 1).font, ws.cell(first, 2).font = Font(name="Calibri", bold=True, size=14), Font(name="Calibri", bold=True)
        for col in [1, 2, *range(FIRST_SCORE_COLUMN, len(HEADERS) + 1)]:
            ws.merge_cells(start_row=first, end_row=last, start_column=col, end_column=col)
    ws.freeze_panes = "C2"
    ws.print_title_rows = "1:1"
    for sheet in [ws, guide]:           # prints on landscape pages, full width
        sheet.page_setup.orientation = "landscape"
        sheet.sheet_properties.pageSetUpPr = PageSetupProperties(fitToPage=True)
        sheet.page_setup.fitToHeight = 0

    for i, width in enumerate([26, 48, 48, 48], start=1):
        guide.column_dimensions["ABCD"[i - 1]].width = width
    for line in RUBRIC:
        guide.append(line)
    for r, cells in enumerate(guide.iter_rows(min_row=1, max_row=len(RUBRIC)), start=1):
        for cell in cells:
            cell.alignment = wrap
            cell.font = Font(name="Calibri", bold=r == 1 or cell.column == 1, color="FFFFFF" if r == 1 else "000000")
            if r == 1:
                cell.fill = head
            elif r == len(RUBRIC):
                cell.fill = to_fill
        guide.row_dimensions[r].height = 20 if r == 1 else 66
    for i, step in enumerate(STEPS):
        guide.cell(len(RUBRIC) + 2 + i, 1, step)
    letter = ws.cell(1, FIRST_SCORE_COLUMN).column_letter
    done = guide.cell(len(RUBRIC) + 3 + len(STEPS), 1)
    done.value = (f"=\"Cases with a relevance score: \"&COUNTA('Score here'!{letter}2:{letter}{row - 1})"
                  f"&\" of {cases['case'].nunique()}\"")
    done.font = Font(name="Calibri", bold=True)
    path.parent.mkdir(parents=True, exist_ok=True)
    book.save(path)


def read_sheet(path):
    """The scored cases: case, relevance, query_fit, price_fit (empty for
    n/a). Cases without any score are skipped; a half-filled case or a value
    outside the scale is an error, so nothing is dropped silently."""
    rows, problems = [], []
    for values in load_workbook(path, data_only=True)["Score here"].iter_rows(min_row=2, values_only=True):
        if values[0] is None:   # the 2nd to 5th wine of a block
            continue
        raw = values[FIRST_SCORE_COLUMN - 1:FIRST_SCORE_COLUMN - 1 + len(SCORES)]
        raw = [None if v is None or str(v).strip() == "" else str(v).strip().lower() for v in raw]
        if all(v is None for v in raw):
            continue
        row = {"case": int(values[0])}
        for s, v in zip(SCORES, raw):
            if s == "price_fit" and v in ("n/a", "na"):
                row[s] = None
            elif v in ("1", "2", "3", "4", "5", "1.0", "2.0", "3.0", "4.0", "5.0"):
                row[s] = int(float(v))
            else:
                problems.append(f"case {row['case']}, {s}: {'empty' if v is None else v}")
        rows.append(row)
    if problems:
        raise ValueError("fix these cells first: " + "; ".join(problems))
    return pd.DataFrame(rows, columns=["case", *SCORES])


def compare(hand, second, key, judge_sets):
    """Agreement per score: student vs the LLM judge, student vs the second
    judge, and second judge vs LLM judge on the same cases. mean_diff is the
    first named minus the second."""
    on = ["query_id", "model"]
    who = {"student": hand.merge(key, on="case"),
           "second_judge": second[second["case"].isin(hand["case"])].merge(key, on="case"),
           "judge": judge_sets}
    rows = []
    for a, b in [("student", "judge"), ("student", "second_judge"), ("second_judge", "judge")]:
        for s in SCORES:
            left = who[a][on + [s]].dropna().rename(columns={s: "human"}).astype({"human": float})
            right = who[b][on + [s]].dropna().rename(columns={s: "judge"}).astype({"judge": float})
            if left.merge(right, on=on).empty:
                continue
            rows.append({"comparison": f"{a}_vs_{b}", "score": s, **agreement(left, right)})
    return pd.DataFrame(rows)


def main():
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    cfg = load_config()
    c = cfg["judge"]["calibration"]
    folder, path = repo_path(c["out_dir"]), repo_path(c["hand_sheet"])
    key = pd.read_csv(folder / "second_judge_key.csv")

    if "--agree" in sys.argv:
        hand = read_sheet(path)
        if hand.empty:
            raise SystemExit(f"No scores yet in {path.name}.")
        table = compare(hand, pd.read_csv(repo_path(c["second_judge"])), key, pd.read_csv(folder / "v2_sets.csv"))
        table.round(3).to_csv(folder / "hand_agreement.csv", index=False)
        log.info("%d of %d cases scored", len(hand), len(key))   # no figures: see the csv
        return

    if path.exists():
        try:
            scored = len(read_sheet(path)) > 0
        except ValueError:      # half-filled is still work to protect
            scored = True
        if scored:
            raise SystemExit(f"{path.name} already holds scores; move it away first.")
    wines = pd.read_parquet(repo_path(cfg["paths"]["processed_dir"]) / "wines.parquet").set_index("wine_id")
    cases = build_cases(key, pd.read_csv(folder / "v2_items.csv"), pd.read_csv(folder / "sample.csv"), wines)
    write_sheet(cases, path)
    log.info("%d cases written to %s", cases["case"].nunique(), path)


if __name__ == "__main__":
    main()
