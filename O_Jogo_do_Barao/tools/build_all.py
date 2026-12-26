#!/usr/bin/env python3
"""모든 대본 .md → .docx, 부별·전체 PDF, 기획서·연속성 노트 PDF 생성.
사용: cd O_Jogo_do_Barao && python3 tools/build_all.py"""
import glob,re,os,subprocess,tempfile
T=os.path.dirname(os.path.abspath(__file__)); W=tempfile.mkdtemp()
for f in glob.glob('대본/*/*.md'): subprocess.run(['pandoc',f,'-o',f[:-3]+'.docx'],check=True)
key=lambda p:int(re.search(r'/(\d+)화',p).group(1)); jobs=[]
os.makedirs('PDF',exist_ok=True)
for b in range(1,5):
    txt=f'<div class="title"><h1 style="border:none">O Jogo do Barão</h1><h2>{b}부 대본 (1~12화)</h2></div>\n\n'
    for f in sorted(glob.glob(f'대본/{b}부/*.md'),key=key): txt+=re.sub(r'\n {5}(\S)',r'  \n\1',open(f).read())+'\n\n'
    md=f'{W}/part{b}.md'; open(md,'w').write(txt); jobs.append((md,f'PDF/O_Jogo_do_Barao_{b}부_대본.pdf',f'{b}부'))
for src,name in [('기획서_v2_2026현안.md','기획서_v2_2026현안'),('기획서.md','기획서_v1'),('연속성_노트.md','연속성_노트')]: jobs.append((src,f'PDF/{name}.pdf',name))
with open(f'{W}/jobs.txt','w') as o:
    for md,pdf,title in jobs:
        html=f'{W}/{os.path.basename(md)[:-3]}.html'
        subprocess.run(['pandoc',md,'-s','--metadata',f'pagetitle={title}','-c',f'{T}/pdf.css','--embed-resources','-o',html],check=True)
        o.write(f'{html}|{os.path.abspath(pdf)}\n')
subprocess.run(['node',f'{T}/topdf.js',f'{W}/jobs.txt'],check=True)
from pypdf import PdfWriter
w=PdfWriter()
for b in range(1,5): w.append(f'PDF/O_Jogo_do_Barao_{b}부_대본.pdf')
w.write('PDF/O_Jogo_do_Barao_전체_대본.pdf')
print('done')
