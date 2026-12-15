"""방제 일지 웹 — 확인서 엑셀 템플릿 변형 생성.

대표님의 공식 확인서 양식(cert_template.xlsx)을 줄 수만큼 미리 늘려 둔
'빈 양식'을 만든다.  웹앱은 로그인 후 이 빈 양식 하나를 받아
값만 채워서 저장하므로, 서식·병합·도장·인쇄영역이 그대로 유지된다.

(원본 로직은 miniapps/skyuncle-spray/app.py 의 행 이동 방식을 그대로 따른다.)
"""
import copy
import io
import os

import openpyxl
from openpyxl.utils.cell import range_boundaries

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "cert_template.xlsx")
OUT = os.path.abspath(os.path.join(HERE, "..", "templates"))

FOOTER_FIRST_ROW = 12
DATA_ROW_STYLE = 10
MAX_ROWS = 30

HEADER_CELLS = [("C3", None), ("G3", None), ("C4", None), ("C5", None),
                ("G5", None), ("C6", None), ("G6", None)]


def shift_boundaries(b, off):
    c1, r1, c2, r2 = b
    return (c1, r1 + off, c2, r2 + off)


def build(n):
    off = n - 2            # 원본 양식에는 데이터 줄이 2줄(10, 11) 있다
    wb = openpyxl.load_workbook(SRC)
    ws = wb["확인서"]

    snap = {}
    for r in range(FOOTER_FIRST_ROW, 23):
        for c in range(1, 9):
            cell = ws.cell(row=r, column=c)
            snap[(r, c)] = (cell.value, copy.copy(cell._style))
        snap[("h", r)] = ws.row_dimensions[r].height

    data_style = {}
    for c in range(1, 9):
        data_style[c] = copy.copy(ws.cell(row=DATA_ROW_STYLE, column=c)._style)
    data_h = ws.row_dimensions[DATA_ROW_STYLE].height

    below = [str(m) for m in list(ws.merged_cells.ranges)
             if range_boundaries(str(m))[1] >= FOOTER_FIRST_ROW]
    for m in below:
        ws.unmerge_cells(m)
    for r in range(FOOTER_FIRST_ROW, 23):
        for c in range(1, 9):
            ws.cell(row=r, column=c).value = None

    # 데이터 줄: 서식만 남기고 값은 비운다
    for i in range(n):
        r = 10 + i
        for c in range(1, 9):
            cell = ws.cell(row=r, column=c)
            cell._style = copy.copy(data_style[c])
            cell.value = None
        ws.row_dimensions[r].height = data_h

    # 꼬리말 이동
    base = 10 + n
    for r in range(FOOTER_FIRST_ROW, 23):
        tr = r + off
        for c in range(1, 9):
            v, st = snap[(r, c)]
            cell = ws.cell(row=tr, column=c, value=v)
            cell._style = st
        ws.row_dimensions[tr].height = snap[("h", r)]

    # 머리·합계·서명란 값 비우기
    for addr, _ in HEADER_CELLS:
        ws[addr] = None
    for c in (1, 6, 7, 8):
        ws.cell(row=base, column=c).value = None
    ws.cell(row=16 + off, column=8).value = None   # 작성일
    ws.cell(row=17 + off, column=8).value = None   # 농업인 서명줄

    keep = [str(m) for m in list(ws.merged_cells.ranges)
            if range_boundaries(str(m))[1] < FOOTER_FIRST_ROW]
    for m in below:
        c1, r1, c2, r2 = shift_boundaries(range_boundaries(m), off)
        ws.merge_cells(start_row=r1, start_column=c1, end_row=r2, end_column=c2)

    for img in ws._images:
        img.anchor._from.row = 17 + off

    ws.print_area = "A1:I{}".format(22 + off)

    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def main():
    os.makedirs(OUT, exist_ok=True)
    for n in range(1, MAX_ROWS + 1):
        data = build(n)
        path = os.path.join(OUT, "cert-{}.xlsx".format(n))
        with open(path, "wb") as f:
            f.write(data)
    # 웹앱이 몇 장까지 되는지 알아야 하므로
    print("wrote", MAX_ROWS, "variants to", OUT,
          "sizes", os.path.getsize(os.path.join(OUT, "cert-1.xlsx")),
          os.path.getsize(os.path.join(OUT, "cert-30.xlsx")))


if __name__ == "__main__":
    main()
