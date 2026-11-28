#!/usr/bin/env python3
"""SESMARIA 교재 기준 검사기.

사용:
  python3 도구/check_sesmaria.py 대본/SESMARIA/2부/3화_*.md   # 화별 검사
  python3 도구/check_sesmaria.py --part 2                      # 부 전체 + 핵심어 반복 검사
"""
import glob
import re
import sys

import spacy

NLP = spacy.load("pt_core_news_sm")
TURN = re.compile(r"^(\d+)\. ([^:]+?): (.*)$")
RO = re.compile(r"\((áudio|lendo|vídeo)\)")

# 부별 기준: 최대 단어, 평균 단어 하한, 화당 접속법·조건법 최소 개수
LEVEL = {
    1: dict(maxw=15, avg=7.5, subj=8, cefr="B1+"),
    2: dict(maxw=18, avg=9.0, subj=12, cefr="B2"),
    3: dict(maxw=20, avg=10.0, subj=16, cefr="B2"),
    4: dict(maxw=22, avg=11.0, subj=20, cefr="B2+"),
    5: dict(maxw=25, avg=12.0, subj=25, cefr="C1"),
}
RO_MAX = 30

# 부별 핵심어: (표시명, 정규식). 부 안에서 3회 이상, 2개 화 이상.
TERMS = {
    1: [("grampo/grampear", r"grampe?[aeo]"), ("escuta", r"\bescutas?\b"), ("araponga", r"arapong"),
        ("fonte", r"\bfontes?\b"), ("cobertura", r"cobertura"), ("queimar a fonte", r"queim\w+ (a|uma) fonte"),
        ("ponto de encontro", r"ponto de encontro"), ("monitoramento", r"monitora"), ("vazar/vazamento", r"\bvaz(a|ou|ar|ad|am|amento)"),
        ("rastrear", r"rastre"), ("geolocalização", r"geolocaliz"), ("metadado", r"metadado"), ("sigilo", r"sigil"),
        ("mandado", r"\bmandados?\b"), ("dossiê", r"dossi[êe]"), ("alvo", r"\balvos?\b"), ("inquérito", r"inqu[ée]rito")],
    2: [("doleiro", r"doleir"), ("laranja", r"\blaranjas?\b"), ("lavagem de dinheiro", r"lavagem"),
        ("conta-bolsão", r"conta-bols"), ("delação premiada", r"dela[çc][ãa]o premiada"), ("compliance", r"compliance"),
        ("offshore", r"offshore"), ("empresa de fachada", r"de fachada"), ("caixa dois", r"caixa dois"),
        ("emenda parlamentar", r"emenda"), ("propina", r"propina"), ("desvio", r"desvi[oa]"),
        ("sonegação", r"sonega"), ("sigilo bancário", r"sigilo banc"), ("operador financeiro", r"operador")],
    3: [("sanção", r"san[çc](ão|ões)"), ("soberania", r"soberan"), ("tarifa/tarifaço", r"tarif"), ("Itamaraty", r"itamaraty"),
        ("relator", r"relator"), ("liminar", r"liminar"), ("acórdão", r"ac[óo]rd[ãa]o"), ("terras raras", r"terras? raras?"),
        ("jazida", r"jazida"), ("contrainteligência", r"contraintelig"), ("agente duplo", r"agente dupl"),
        ("golpe/golpista", r"golp(e|ista)"), ("retaliação", r"retalia"), ("chancelaria/chanceler", r"chancel"), ("embaixada", r"embaixad")],
    4: [("garimpo/garimpeiro", r"garimp"), ("grilagem/grileiro", r"gril(agem|eir)"), ("crédito de carbono", r"cr[ée]ditos? de carbono"),
        ("ribeirinho", r"ribeirinh"), ("igarapé", r"igarap"), ("desmatamento", r"desmat"), ("terra indígena", r"terras? ind[íi]gena"),
        ("demarcação", r"demarca"), ("cartório", r"cart[óo]rio"), ("mercúrio", r"merc[úu]rio"), ("licença ambiental", r"licen[çc]a ambiental"),
        ("cúpula", r"c[úu]pula"), ("balsa", r"\bbalsas?\b")],
    5: [("urna", r"\burnas?\b"), ("apuração", r"apura[çc]"), ("segundo turno", r"segundo turno"), ("deepfake", r"deepfake"),
        ("disparo em massa", r"disparo"), ("boletim de urna", r"boletim"), ("TSE", r"\btse\b"), ("desinformação", r"desinforma"),
        ("mesário", r"mes[áa]ri"), ("pesquisa eleitoral", r"pesquisas?( eleitora|\b)"), ("inelegível", r"ineleg"),
        ("totalização", r"totaliza"), ("impugnação", r"impugna")],
}


def turns_of(path):
    out = []
    for line in open(path, encoding="utf-8").read().splitlines():
        m = TURN.match(line)
        if m:
            out.append(m.group(3))
    return out


def check_episode(path):
    b = int(re.search(r"SESMARIA/(\d)부", path).group(1))
    lv = LEVEL[b]
    ts = turns_of(path)
    errs = []
    words = 0
    ro = 0
    for i, t in enumerate(ts, 1):
        w = len(RO.sub("", t).split())
        words += w
        if RO.search(t):
            ro += 1
            if w > RO_MAX:
                errs.append(f"t{i} 낭독 {w}w>{RO_MAX}")
        elif w > lv["maxw"]:
            errs.append(f"t{i} {w}w>{lv['maxw']}")
    if ro > 3:
        errs.append(f"낭독 {ro}회>3")
    subj = 0
    for d in NLP.pipe([RO.sub("", t) for t in ts]):
        for tok in d:
            if tok.pos_ in ("VERB", "AUX") and (set(tok.morph.get("Mood")) & {"Sub", "Cnd"} or "Pqp" in tok.morph.get("Tense")):
                subj += 1
            # 구어 복합 대과거: tinha/havia + 과거분사 (tinha feito)
            elif (tok.lemma_.lower() in ("ter", "haver") and "Imp" in tok.morph.get("Tense")
                  and tok.i + 1 < len(d) and "Part" in d[tok.i + 1].morph.get("VerbForm")):
                subj += 1
    avg = words / max(1, len(ts))
    if len(ts) != 150:
        errs.append(f"턴 {len(ts)}≠150")
    if avg < lv["avg"]:
        errs.append(f"평균 {avg:.2f}<{lv['avg']}")
    if subj < lv["subj"]:
        errs.append(f"접속법·조건법 {subj}<{lv['subj']}")
    status = "OK" if not errs else "FAIL"
    print(f"{status} {path.split('SESMARIA/')[1]} | 턴 {len(ts)} | 평균 {avg:.2f} | 접속·조건 {subj} | 낭독 {ro}" + ("" if not errs else " | " + "; ".join(errs[:10])))
    return not errs


def check_part(b):
    files = sorted(glob.glob(f"대본/SESMARIA/{b}부/*.md"), key=lambda f: int(re.search(r"/(\d+)화", f).group(1)))
    ok = all([check_episode(f) for f in files])
    texts = {f: " ".join(turns_of(f)).lower() for f in files}
    print(f"-- {b}부 핵심어 (기준: 부 전체 3회 이상, 2개 화 이상)")
    for name, rx in TERMS[b]:
        per = {f: len(re.findall(rx, t)) for f, t in texts.items()}
        n = sum(per.values())
        eps = sum(1 for v in per.values() if v)
        good = n >= 3 and eps >= 2
        ok &= good
        print(f"  {'OK ' if good else 'LOW'} {name}: {n}회 / {eps}개 화")
    prev = [(nm, rx) for p in range(1, b) for nm, rx in TERMS[p]]
    if prev:
        alltext = " ".join(texts.values())
        rec = [nm for nm, rx in prev if re.search(rx, alltext)]
        good = len(rec) >= 5
        ok &= good
        print(f"  {'OK ' if good else 'LOW'} 이전 부 핵심어 재등장 {len(rec)}개 (기준 5개 이상)")
    return ok


if __name__ == "__main__":
    if sys.argv[1] == "--part":
        sys.exit(0 if check_part(int(sys.argv[2])) else 1)
    sys.exit(0 if all([check_episode(a) for a in sys.argv[1:]]) else 1)
