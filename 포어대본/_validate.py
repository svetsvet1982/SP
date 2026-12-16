import re,sys,glob
def check(p):
    t=open(p,encoding='utf-8').read().split('\n')
    err=[]
    turns=[];scenes=0;expr=0;sec=None
    i=0
    while i<len(t):
        l=t[i]
        if l.startswith('## '): sec=l
        if l.startswith('### 장면'): scenes+=1
        if sec and sec.startswith('## 핵심') and re.match(r'^- \*\*.+\*\* — .+',l): expr+=1
        m=re.match(r'^(\d{3})\. ([^:\n]{1,40}): (.+)$',l)
        if m:
            ko=t[i+1] if i+1<len(t) else ''
            if not re.match(r'^ {5}\S[^:]{0,30}: .+',ko): err.append(f'번역 줄 누락/형식 오류: {m.group(1)}')
            turns.append((int(m.group(1)),m.group(3)))
        i+=1
    n=len(turns)
    if n<130: err.append(f'턴 {n} < 130')
    if [a for a,_ in turns]!=list(range(1,n+1)): err.append('턴 번호가 001부터 연속이 아님')
    if not 8<=scenes<=12: err.append(f'장면 {scenes} (8~12 필요)')
    if expr<12: err.append(f'핵심 표현 {expr} < 12')
    short=sum(1 for _,x in turns if len(x.split())<4)
    if n and short/n>0.2: err.append(f'짧은 턴(4단어 미만) 비율 {short/n:.0%} > 20%')
    avg=sum(len(x.split()) for _,x in turns)/max(n,1)
    return n,scenes,expr,avg,short,err
bad=0
for a in sys.argv[1:]:
    for p in sorted(glob.glob(a)):
        n,s,e,avg,short,err=check(p)
        print(('OK  ' if not err else 'FAIL'),p.split('/')[-1],f'턴{n} 장면{s} 표현{e} 평균{avg:.1f}단어 짧은턴{short}',*err,sep=' | ' if err else ' ')
        bad+=bool(err)
sys.exit(1 if bad else 0)
