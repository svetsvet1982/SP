import re,sys,glob,unicodedata,os
base='/home/user/SP/포어대본'
def key(s): return unicodedata.normalize('NFD',s.lower()).encode('ascii','ignore').decode()
for n in range(1,12):
    d={}
    for p in sorted(glob.glob(f'{base}/{n}부/*화_*.md')):
        ep=re.match(r'(\d+)화',os.path.basename(p)).group(1)
        sec=None
        for l in open(p,encoding='utf-8'):
            if l.startswith('## '): sec=l
            m=re.match(r'^- \*\*(.+?)\*\* — (.+)',l)
            if m and sec and sec.startswith('## 핵심'):
                d.setdefault(m.group(1).strip(),[m.group(2).strip(),[]])[1].append(int(ep))
    if not d: continue
    out=[f'# {n}부 A–Z 색인 (핵심 표현 {len(d)}개)\n']
    cur=None
    for w in sorted(d,key=lambda x:(key(x),x)):
        c=key(w)[:1].upper()
        if c!=cur: out.append(f'\n## {c}\n'); cur=c
        out.append(f'- **{w}** — {d[w][0]} · {", ".join(str(e)+"화" for e in d[w][1])}')
    open(f'{base}/{n}부/_색인_A-Z.md','w',encoding='utf-8').write('\n'.join(out)+'\n')
    print(n,'부 색인',len(d))
