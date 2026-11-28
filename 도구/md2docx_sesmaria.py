#!/usr/bin/env python3
"""SESMARIA 대본 .md → .docx 변환기 (기존 1부 워드본 포맷 계승).

사용: python3 도구/md2docx_sesmaria.py 대본/SESMARIA/1부/1화_*.md [...]
각 .md 옆에 같은 이름의 .docx를 만든다.
"""
import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor, Cm

NAVY = RGBColor(0x1F, 0x38, 0x64)
GREY = RGBColor(0x80, 0x80, 0x80)
DARK = RGBColor(0x40, 0x40, 0x40)
MID = RGBColor(0x59, 0x59, 0x59)
GOLD = RGBColor(0x7F, 0x60, 0x00)
INK = RGBColor(0x1A, 0x1A, 0x1A)

ROLES = {
    "HENRIQUE": "전직 ABIN 정보관, 모오카 출신 (46)",
    "OTÁVIO": "ABIN 전 작전국장, Henrique의 스승",
    "DÉBORA": "연방경찰(PF) 수사관, 헤시피 출신",
    "LUÍSA": "독립매체 「Ponto Cego」 탐사기자",
    "TATU": "예비역 통신부사관, 택시기사",
    "NANDA": "Capão Redondo의 해커",
    "AUGUSTO": "상원의원, 센트랑의 킹메이커",
    "VITÓRIA": "Sesmaria Capital CEO",
    "LOURENÇO": "핀테크 PagLivre CEO",
    "IVAN": "전직 ROTA 출신 청부업자",
    "JACK": "주브라질 미 대사관 「무역 담당관」",
    "LIN": "중국 광산 컨소시엄 대표",
    "MARCELA": "Henrique의 전처, 조세 변호사",
    "BIA": "Henrique의 딸",
    "DONA KEIKO": "Henrique의 어머니",
    "KEIKO": "Henrique의 어머니",
    "RUI": "STF 판사",
    "HÉLIO": "예비역 장군",
    "JANDIRA": "원주민 지도자 (Tembé)",
    "RENATO": "전직 ABIN 정보관, Henrique의 옛 동료",
    "CLÁUDIA": "Renato의 아내",
    "VOZ": "정체불명의 목소리",
}


def run(p, text, size, bold=None, italic=None, color=None):
    r = p.add_run(text)
    r.font.size = Pt(size)
    r.bold = bold
    r.italic = italic
    if color is not None:
        r.font.color.rgb = color
    return r


def centered(doc, text, size, **kw):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run(p, text, size, **kw)
    return p


def add_page_number(par):
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run(par, "—  ", 9, color=GREY)
    r = par.add_run()
    for tag, txt in (("begin", None), (None, "PAGE"), ("end", None)):
        if tag:
            el = OxmlElement("w:fldChar")
            el.set(qn("w:fldCharType"), tag)
        else:
            el = OxmlElement("w:instrText")
            el.set(qn("xml:space"), "preserve")
            el.text = txt
        r._r.append(el)
    r.font.size = Pt(9)
    run(par, "  —", 9, color=GREY)


TURN = re.compile(r"^(\d+)\.\s+([^:]+?):\s+(.*)$")
KO = re.compile(r"^\s{3,}([^:]+?):\s+(.*)$")


def convert(md_path: Path):
    lines = md_path.read_text(encoding="utf-8").splitlines()
    m = re.match(r"# SESMARIA — (\d+)부 (\d+)화", lines[0])
    bu, hwa = m.group(1), m.group(2)
    t = re.match(r"## (.+?) \((.+)\)\s*$", lines[2])
    title_pt, title_ko = t.group(1), t.group(2)

    meta = {}
    for ln in lines:
        mm = re.match(r"> - ([^:]+):\s*(.*)", ln)
        if mm:
            meta[mm.group(1).strip()] = mm.group(2).strip()
            sub = re.search(r"서사 기능:\s*(.*)", mm.group(2))
            if sub:
                meta["서사 기능"] = sub.group(1).strip()

    doc = Document()
    normal = doc.styles["Normal"]
    normal.font.name = "Noto Sans CJK KR"
    rfonts = normal.element.get_or_add_rPr().get_or_add_rFonts()
    for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rfonts.set(qn(attr), "Noto Sans CJK KR")
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21), Cm(29.7)
    sec.left_margin = sec.right_margin = Cm(2.2)
    hp = sec.header.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run(hp, f"SESMARIA — {bu}부 · {hwa}화 · {title_pt}", 8, color=GREY)
    add_page_number(sec.footer.paragraphs[0])

    centered(doc, "SESMARIA", 15, bold=True, color=GREY)
    centered(doc, "정치첩보 스릴러 · 포르투갈어 낭독 교재", 13, color=GREY)
    centered(doc, f"{bu}부 · {hwa}화", 12, bold=True, color=NAVY)
    centered(doc, title_pt, 20, bold=True, italic=True, color=NAVY)
    centered(doc, title_ko, 12, color=DARK)
    centered(doc, meta.get("난이도", ""), 9, color=MID)
    centered(doc, "지문 없이 대사만으로 구성 · 포르투갈어 본문 + 한국어 대역", 9, color=MID)
    centered(doc, "등장인물", 10, bold=True, color=NAVY)
    for name in [n.strip() for n in re.split(r"[,，]", meta.get("등장인물", "")) if n.strip()]:
        base = re.sub(r"\(.*?\)", "", name).strip()
        key = base.upper()
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run(p, key + "  ", 10, bold=True)
        extra = re.search(r"\((.*?)\)", name)
        run(p, ROLES.get(key, extra.group(1) if extra else ""), 9, color=MID)
    for k in ("서사 기능", "배경", "반영 현안"):
        if k in meta:
            p = doc.add_paragraph()
            run(p, f"※ {k}: {meta[k]}", 8, italic=True, color=GREY)
    doc.add_paragraph()

    i = 0
    in_script = False
    tail_mode = None
    while i < len(lines):
        ln = lines[i]
        if ln.startswith("## 대본"):
            in_script = True
        elif in_script and ln.startswith("### "):
            p = doc.add_paragraph()
            run(p, ln[4:].strip(), 12, bold=True, color=NAVY)
        elif in_script and TURN.match(ln):
            _, name, pt = TURN.match(ln).groups()
            p = doc.add_paragraph()
            p.paragraph_format.space_after = Pt(0)
            run(p, name.strip(), 10, bold=True, color=GOLD)
            run(p, "   " + pt.strip(), 11, color=INK)
            if i + 1 < len(lines) and KO.match(lines[i + 1]):
                i += 1
                ko = KO.match(lines[i]).group(2)
                q = doc.add_paragraph()
                q.paragraph_format.left_indent = Cm(0.6)
                run(q, ko.strip(), 9, italic=True, color=GREY)
        elif ln.startswith("## ") and in_script:
            tail_mode = ln[3:].strip()
            p = doc.add_paragraph()
            run(p, tail_mode, 12, bold=True, color=NAVY)
        elif tail_mode and ln.strip() and not ln.startswith("---"):
            p = doc.add_paragraph()
            run(p, ln.lstrip("-* ").strip(), 10, color=DARK)
        i += 1

    out = md_path.with_suffix(".docx")
    doc.save(out)
    return out


if __name__ == "__main__":
    for a in sys.argv[1:]:
        print(convert(Path(a)))
