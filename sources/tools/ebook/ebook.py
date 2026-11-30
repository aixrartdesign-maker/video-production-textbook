"""Make an e-book PDF: bookmarks (outline) from the built HTML + page map, smaller images.
usage: ebook.py <book_dir> <print_pdf> <out_pdf> <title> <author> <lang>"""
import re,json,sys,subprocess,os,html
from pypdf import PdfReader,PdfWriter
bd,src,out,title,author,lang=sys.argv[1:7]
H=open(bd+'/book_final.html',encoding='utf-8').read()
pm=json.load(open(bd+'/pagemap.json'))
els=list(re.finditer(r'<(section|article) class="([^"]*)"[^>]*id="([^"]+)"[^>]*>',H))
def txt(s): return re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',s))).strip()
items=[];seen_tpl=False
for i,m in enumerate(els):
    cls,id_=m.group(2).split(),m.group(3)
    seg=H[m.end():els[i+1].start() if i+1<len(els) else len(H)][:6000]
    if id_ not in pm or 'blankpg' in cls or id_.startswith(('blank','memo')): continue
    pg=pm[id_]
    def first(tag):
        x=re.search(r'<'+tag+r'[^>]*>(.*?)</'+tag+'>',seg,re.S); return txt(x.group(1)) if x else ''
    if 'part' in cls:
        n=re.search(r'PART\s*</?[^>]*>?\s*(\d+)|(\d+)',txt(seg)); h=first('h1') or first('h2')
        num=re.search(r'\b(\d{2})\b',txt(seg)[:200]); lab=f"PART {num.group(1)}" if num else 'PART'
        items.append((0,f"{lab} {h}".strip(),pg))
    elif 'sec' in cls or 'essay' in cls or 'part-end' in cls:
        num=re.search(r'class="num">([^<]*)<',seg); h=first('h2') or first('h1')
        if not h: continue
        lvl=1 if 'sec' in cls and id_.startswith('s') or 'essay' in cls or 'part-end' in cls else 0
        if id_.startswith('app') or id_ in ('fig-list',) : lvl=0
        items.append((lvl,(num.group(1)+' ' if num else '')+h,pg))
    elif 'tpl' in cls:
        if seen_tpl: continue
        seen_tpl=True; h=first('h1') or first('h2'); items.append((0,h,pg))
    elif any(c in cls for c in ('front','feature','cover','backcover')) and 'halftitle' not in cls or 'afterword' in id_:
        h=first('h1') or first('h2')
        if 'cover' in cls: h=title
        if 'backcover' in cls: continue
        if h: items.append((0,h[:90],pg))
    elif 'page' in cls:
        h=first('h1') or first('h2')
        if h: items.append((1 if items and items[-1][0]>=0 else 0,h[:90],pg))
# shrink images first, then add outline
tmp=out+'.tmp.pdf'
subprocess.run(['python3','/home/claude/work/ghpub/shrink.py',src,tmp],check=True,capture_output=True)
r=PdfReader(tmp); w=PdfWriter(); w.append(r)
parent=None
for lvl,t,pg in sorted(items,key=lambda x:x[2]) if False else items:
    p=min(max(pg-1,0),len(r.pages)-1)
    if lvl==0: parent=w.add_outline_item(t[:120],p)
    else: w.add_outline_item(t[:120],p,parent=parent)
w.add_metadata({'/Title':title,'/Author':author,'/Language':lang})
w.page_mode='/UseOutlines'
with open(out,'wb') as f: w.write(f)
os.remove(tmp)
print(os.path.basename(out),len(r.pages),'pages',len(items),'bookmarks',round(os.path.getsize(out)/1e6,1),'MB')
