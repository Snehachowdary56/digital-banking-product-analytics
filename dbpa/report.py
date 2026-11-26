"""Write the Excel workbook (with charts), the SQLite database and the written summaries."""
from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd
from openpyxl import load_workbook
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.chart.series import SeriesLabel
from openpyxl.styles import Font, PatternFill

HEADER = PatternFill("solid", fgColor="1F3A68")


def _style(ws):
    for c in ws[1]:
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = HEADER
    for col in ws.columns:
        width = max(len(str(c.value)) if c.value is not None else 0 for c in col)
        ws.column_dimensions[col[0].column_letter].width = min(max(10, width + 2), 60)


def excel(path: Path, sheets: dict[str, pd.DataFrame]) -> None:
    with pd.ExcelWriter(path, engine="openpyxl") as xw:
        for name, df in sheets.items():
            df.to_excel(xw, sheet_name=name, index=False)
    wb = load_workbook(path)
    for ws in wb.worksheets:
        _style(ws)

    f = wb["Funnel"]  # columns: variant, step, reached, share_of_start, ...
    ch = BarChart()
    ch.title, ch.y_axis.title = "Onboarding funnel: share of sessions reaching each step", "Share of sessions"
    n = (f.max_row - 1) // 2
    for start, label in ((2, "A (current)"), (2 + n, "B (new ID check)")):
        ch.add_data(Reference(f, min_col=4, min_row=start, max_row=start + n - 1), titles_from_data=False)
        ch.series[-1].tx = SeriesLabel(v=label)
    ch.set_categories(Reference(f, min_col=2, min_row=2, max_row=1 + n))
    ch.width, ch.height = 22, 10
    f.add_chart(ch, "I2")

    w = wb["Weekly KPIs"]
    lc = LineChart()
    lc.title, lc.y_axis.title = "Weekly conversion (application started to account opened)", "Conversion"
    lc.add_data(Reference(w, min_col=5, min_row=1, max_row=w.max_row), titles_from_data=True)
    lc.add_data(Reference(w, min_col=6, min_row=1, max_row=w.max_row), titles_from_data=True)
    lc.set_categories(Reference(w, min_col=1, min_row=2, max_row=w.max_row))
    lc.width, lc.height = 22, 10
    w.add_chart(lc, "K2")

    p = wb["Pain Points"]
    bc = BarChart()
    bc.type = "bar"
    bc.title = "Low-rated (1-2 star) app reviews by theme"
    bc.add_data(Reference(p, min_col=4, min_row=1, max_row=p.max_row), titles_from_data=True)
    bc.set_categories(Reference(p, min_col=1, min_row=2, max_row=p.max_row))
    bc.width, bc.height = 18, 9
    p.add_chart(bc, "I2")
    wb.save(path)


def sqlite(path: Path, tables: dict[str, pd.DataFrame]) -> None:
    if path.exists():
        path.unlink()
    with sqlite3.connect(path) as con:
        for name, df in tables.items():
            df.to_sql(name, con, index=False)


def pct(x: float) -> str:
    return f"{x * 100:.1f}%"
