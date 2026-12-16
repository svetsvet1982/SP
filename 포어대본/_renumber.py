import re,sys
for p in sys.argv[1:]:
    t=open(p,encoding='utf-8').read().split('\n'); n=0; out=[]
    for l in t:
        m=re.match(r'^(\d{3})\. (.*)$',l)
        if m and re.match(r'^[^:\n]{1,40}: ',m.group(2)): n+=1; l=f'{n:03d}. {m.group(2)}'
        out.append(l)
    open(p,'w',encoding='utf-8').write('\n'.join(out)); print(p.split('/')[-1],n,'턴')
