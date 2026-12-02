#!/usr/bin/env python3
"""Build the team-standard research Excel report from research_log.json.

Usage:
  python3 build_report.py research_log.json                 # saves to ~/Desktop/YYMMDD_<topic>_리서치_v1.xlsx
  python3 build_report.py research_log.json --out-dir DIR   # choose the folder
  python3 build_report.py research_log.json --out FILE.xlsx # exact path (version bumped if it exists)
  python3 build_report.py research_log.json --factbank      # fact bank only: every fact, one table

Fact-bank logs (questions with 'facts'): the final report shows, per question, the
user's so what row and the 'keep' facts (drill-downs right after the fact they came
from); a second sheet 'Raw 팩트' lists every fact with its status and thread.

The layout copies ~/Desktop/리서치 보고 엑셀 포맷.xlsx: one sheet, a summary block,
then one block per question (question row, 답변|근거|출처 header, answer rows).
Existing files are never overwritten: _v1 becomes _v2, _v3, ...
"""
import argparse
import datetime
import importlib.util
import json
import math
import os
import re
import sys
import unicodedata

try:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
except ImportError:
    sys.exit("openpyxl is not installed. Run: pip3 install --user openpyxl")

HERE = os.path.dirname(os.path.abspath(__file__))
VALIDATOR = os.path.join(HERE, "..", "..", "source-logging", "scripts", "validate_log.py")

# ---- format taken from the example file
FONT_NAME = "맑은 고딕"
FONT_SIZE = 12
COL_WIDTHS = {"A": 30, "B": 62, "C": 48}
SUMMARY_FILL = "CAEEFB"   # theme accent4, tint 0.8
HEADER_FILL = "83CBEB"    # theme accent1, tint 0.6
LINK_COLOR = "0563C1"
LINE_HEIGHT = 17          # points per wrapped line at 12pt
MIN_ROW_HEIGHT = 17

LABELS = {
    "ko": {
        "summary": "[답변 요약]",
        "headers": ("답변", "근거", "출처"),
        "background": "요청 배경",
        "location": "원문 위치",
        "source": "출처",
        "published": "발행",
        "accessed": "접근",
        "grade": "신뢰도",
        "calc": "계산",
        "file_word": "리서치",
        "so_what": "So what",
        "factbank_word": "팩트뱅크",
        "raw_sheet": "Raw 팩트",
        "dug_from": "파고든 경로",
        "table": ("질문", "F번호", "상태", "스레드", "상위 F번호", "파고든 질문", "팩트", "수치", "출처명", "URL", "발행", "신뢰도"),
    },
    "en": {
        "summary": "[Summary]",
        "headers": ("Answer", "Rationale", "Source"),
        "background": "Background",
        "location": "Location",
        "source": "Source",
        "published": "Published",
        "accessed": "Accessed",
        "grade": "Grade",
        "calc": "Calculation",
        "file_word": "Research",
        "so_what": "So what",
        "factbank_word": "FactBank",
        "raw_sheet": "Raw facts",
        "dug_from": "Drilled from",
        "table": ("Question", "Fact ID", "Status", "Thread", "Parent", "Question asked", "Fact", "Figures", "Source", "URL", "Published", "Grade"),
    },
}


def load_validator():
    spec = importlib.util.spec_from_file_location("validate_log", VALIDATOR)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def font(bold=False, link=False):
    if link:
        return Font(name=FONT_NAME, size=FONT_SIZE, underline="single", color=LINK_COLOR)
    return Font(name=FONT_NAME, size=FONT_SIZE, bold=bold)


def fill(hex_color):
    return PatternFill(fill_type="solid", start_color="FF" + hex_color, end_color="FF" + hex_color)


def display_width(line):
    """Approximate Excel width units: CJK/full-width characters count double."""
    return sum(2 if unicodedata.east_asian_width(ch) in ("W", "F") else 1 for ch in line)


def wrapped_lines(text, col_width):
    usable = max(col_width * 0.95, 1)
    lines = 0
    for line in str(text).split("\n"):
        lines += max(1, math.ceil(display_width(line) / usable))
    return lines


def row_height(cells):
    """cells: list of (text, column_width)."""
    lines = max(wrapped_lines(t, w) for t, w in cells) if cells else 1
    return max(MIN_ROW_HEIGHT, lines * LINE_HEIGHT + 4)


def source_year(src):
    pub = str(src.get("published", ""))
    return pub[:4] if re.match(r"^\d{4}", pub) else src.get("accessed", "")[:4]


def build_rationale(answer, src_by_id, L):
    """Works for an old-format answer (rationale) or a fact (detail, parent, asked)."""
    parts = []
    body = (answer.get("rationale") or answer.get("detail") or "").rstrip()
    if body:
        parts.append(body)
    if answer.get("parent"):
        trail = "%s: %s" % (L["dug_from"], answer["parent"])
        if answer.get("asked"):
            trail += " → \"%s\"" % answer["asked"].strip()
        parts.append(trail)
    sources = [src_by_id[s] for s in answer["source_ids"]]
    calcs = [f for f in answer.get("figures", []) if f.get("method") == "calculated" and f.get("calculation")]
    for f in calcs:
        parts.append("%s: %s" % (L["calc"], f["calculation"]))
    parts.append(" ".join("[%s: %s, %s]" % (L["source"], s["name"], source_year(s)) for s in sources))
    return "\n".join(parts)


def build_source_cell(answer, src_by_id, L):
    lines = []
    for s in (src_by_id[sid] for sid in answer["source_ids"]):
        lines.append(s["url"])
        lines.append("%s %s / %s %s / %s %s" % (
            L["published"], s["published"], L["accessed"], s["accessed"], L["grade"], s["grade"]))
    return "\n".join(lines)


def ordered_keep_facts(facts):
    """Kept facts, each drill-down placed right after the fact it came from."""
    keep = [f for f in facts if f.get("status") == "keep"]
    ids = {f["id"] for f in keep}
    children = {}
    for f in keep:
        if f.get("parent") in ids:
            children.setdefault(f["parent"], []).append(f)
    out = []

    def walk(f):
        out.append(f)
        for c in children.get(f["id"], []):
            walk(c)

    for f in keep:
        if f.get("parent") not in ids:
            walk(f)
    return out


def fmt_value(v):
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        return "{:,}".format(int(v) if float(v).is_integer() else v)
    return str(v)


def figures_text(fact):
    return "\n".join("%s: %s %s (%s)" % (g["label"], fmt_value(g["value"]), g["unit"], g["year"])
                     for g in fact.get("figures", []))


def write_fact_table(ws, log, L):
    """One row per fact across all questions (fact bank / Raw sheet)."""
    src_by_id = {s["id"]: s for s in log["sources"]}
    widths = (10, 8, 7, 16, 9, 26, 60, 36, 20, 30, 10, 7)
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[ws.cell(row=1, column=i).column_letter].width = w
    wrap = Alignment(vertical="top", wrap_text=True)
    for i, label in enumerate(L["table"], start=1):
        c = ws.cell(row=1, column=i, value=label)
        c.font = font(bold=True)
        c.fill = fill(HEADER_FILL)
        c.alignment = wrap
    row = 2
    for q in log["questions"]:
        for f in q.get("facts") or []:
            srcs = [src_by_id[x] for x in f["source_ids"] if x in src_by_id]
            vals = (q.get("id", ""), f["id"], f.get("status", "new"), f.get("thread") or "",
                    f.get("parent") or "", f.get("asked") or "", f["text"].strip(), figures_text(f),
                    "\n".join(s["name"] for s in srcs), "\n".join(s["url"] for s in srcs),
                    "\n".join(str(s["published"]) for s in srcs), "\n".join(s["grade"] for s in srcs))
            for i, v in enumerate(vals, start=1):
                c = ws.cell(row=row, column=i, value=v)
                c.alignment = wrap
                c.font = font(link=(i == 10))
            if srcs:
                ws.cell(row=row, column=10).hyperlink = srcs[0]["url"]
            ws.row_dimensions[row].height = row_height([(vals[6], widths[6]), (vals[7], widths[7]), (vals[9], widths[9])])
            row += 1
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = "A1:L%d" % max(row - 1, 1)


def build_factbank(log):
    L = LABELS[log["language"]]
    wb = Workbook()
    ws = wb.active
    ws.title = L["factbank_word"]
    write_fact_table(ws, log, L)
    return wb


def build_workbook(log):
    L = LABELS[log["language"]]
    src_by_id = {s["id"]: s for s in log["sources"]}

    wb = Workbook()
    ws = wb.active
    ws.title = "Sheet1"
    for col, w in COL_WIDTHS.items():
        ws.column_dimensions[col].width = w
    full_width = sum(COL_WIDTHS.values())

    wrap_left = Alignment(horizontal="left", vertical="center", wrap_text=True)
    wrap = Alignment(vertical="center", wrap_text=True)
    center = Alignment(horizontal="center", vertical="center", wrap_text=True)

    # summary block
    summary = "%s\n%s" % (L["summary"], log["summary"].strip())
    ws["A1"] = summary
    ws.merge_cells("A1:C1")
    for col in "ABC":
        c = ws["%s1" % col]
        c.font = font(bold=True)
        c.fill = fill(SUMMARY_FILL)
        c.alignment = wrap_left
    ws.row_dimensions[1].height = row_height([(summary, full_width)])

    row = 3
    for qi, q in enumerate(log["questions"], start=1):
        qid = q.get("id") or "Q%d" % qi
        qtext = "%s. %s" % (qid, q["question"].strip())
        if q.get("background"):
            qtext += " (%s: %s)" % (L["background"], q["background"].strip())
        ws.cell(row=row, column=1, value=qtext)
        ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=3)
        for col in range(1, 4):
            c = ws.cell(row=row, column=col)
            c.font = font()
            c.fill = fill(HEADER_FILL)
            c.alignment = center
        ws.row_dimensions[row].height = row_height([(qtext, full_width)])
        row += 1

        if q.get("facts"):
            sw = "%s: %s" % (L["so_what"], q.get("so_what", "").strip())
            ws.cell(row=row, column=1, value=sw)
            ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=3)
            for col in range(1, 4):
                c = ws.cell(row=row, column=col)
                c.font = font(bold=True)
                c.fill = fill(SUMMARY_FILL)
                c.alignment = wrap_left
            ws.row_dimensions[row].height = row_height([(sw, full_width)])
            row += 1

        for col, label in enumerate(L["headers"], start=1):
            c = ws.cell(row=row, column=col, value=label)
            c.font = font()
            c.fill = fill(HEADER_FILL)
            c.alignment = wrap
        ws.row_dimensions[row].height = MIN_ROW_HEIGHT
        row += 1

        rows = ordered_keep_facts(q["facts"]) if q.get("facts") else q["answers"]
        for a in rows:
            first = ("[%s] %s" % (a["id"], a["text"].strip())) if "text" in a else a["answer"].strip()
            texts = [first, build_rationale(a, src_by_id, L), build_source_cell(a, src_by_id, L)]
            for col, text in enumerate(texts, start=1):
                c = ws.cell(row=row, column=col, value=text)
                c.alignment = wrap
                c.font = font(link=(col == 3))
            first_url = src_by_id[a["source_ids"][0]]["url"]
            ws.cell(row=row, column=3).hyperlink = first_url
            ws.row_dimensions[row].height = row_height(
                [(texts[0], COL_WIDTHS["A"]), (texts[1], COL_WIDTHS["B"]), (texts[2], COL_WIDTHS["C"])])
            row += 1
        row += 1  # blank row between blocks

    ws.sheet_view.selection[0].activeCell = "A1"
    ws.sheet_view.selection[0].sqref = "A1"
    if any(q.get("facts") for q in log["questions"]):
        write_fact_table(wb.create_sheet(L["raw_sheet"]), log, L)
    return wb


def safe_topic(topic):
    t = re.sub(r"[\\/:*?\"<>|\s]+", "_", topic.strip()).strip("_")
    return t or "research"


def next_free_path(path):
    """Never overwrite: bump _vN (or append _v2) until the name is free."""
    if not os.path.exists(path):
        return path
    base, ext = os.path.splitext(path)
    m = re.search(r"_v(\d+)$", base)
    stem, n = (base[: m.start()], int(m.group(1))) if m else (base, 1)
    while True:
        n += 1
        candidate = "%s_v%d%s" % (stem, n, ext)
        if not os.path.exists(candidate):
            return candidate


def main(argv):
    ap = argparse.ArgumentParser(description="Build the research Excel report.")
    ap.add_argument("log", help="path to research_log.json")
    ap.add_argument("--out", help="exact output .xlsx path")
    ap.add_argument("--out-dir", default=os.path.expanduser("~/Desktop"), help="output folder (default ~/Desktop)")
    ap.add_argument("--factbank", action="store_true", help="build the fact bank (all facts, one table) instead of the report")
    args = ap.parse_args(argv[1:])

    try:
        with open(args.log, encoding="utf-8") as fh:
            log = json.load(fh)
    except (OSError, ValueError) as exc:
        sys.exit("ERROR: cannot read %s: %s" % (args.log, exc))

    has_facts = any(isinstance(q, dict) and q.get("facts") for q in log.get("questions") or [])
    if args.factbank and not has_facts:
        sys.exit("ERROR: --factbank needs questions with 'facts'.")
    stage = "collect" if args.factbank else ("final" if has_facts else "any")
    errors, warnings = load_validator().validate(log, stage)
    for w in warnings:
        print("WARNING:", w)
    if errors:
        for e in errors:
            print("ERROR:", e)
        sys.exit("\nNot built: fix the %d error(s) in %s first." % (len(errors), args.log))

    if args.out:
        out = os.path.abspath(os.path.expanduser(args.out))
    else:
        L = LABELS[log["language"]]
        word = L["factbank_word"] if args.factbank else L["file_word"]
        name = "%s_%s_%s_v1.xlsx" % (datetime.date.today().strftime("%y%m%d"), safe_topic(log["topic"]), word)
        out = os.path.join(os.path.abspath(os.path.expanduser(args.out_dir)), name)
    out = next_free_path(out)
    os.makedirs(os.path.dirname(out), exist_ok=True)

    (build_factbank(log) if args.factbank else build_workbook(log)).save(out)
    print("Saved:", out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
