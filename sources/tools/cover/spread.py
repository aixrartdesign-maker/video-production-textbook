"""Print cover spread (back | spine | front) with 3 mm bleed on all sides, for perfect binding.
usage: python3 spread.py <lang> <pages> <caliper_mm_per_leaf>"""
import sys, re, os, subprocess, math
import os
S=os.environ.get('COVER_S','/home/claude/work')
lang, pages, cal = sys.argv[1], int(sys.argv[2]), float(sys.argv[3])
bdir = {'ko':'book','en':'book_en','de':'book_de','ru':'book_ru'}.get(lang, f'book_{lang}')
spine = math.ceil((pages/2*cal + 0.5)*2)/2          # leaves x caliper + cover allowance, rounded up to 0.5 mm
B=3; W=210; H=297; TW=B+W+spine+W+B; TH=B+H+B
src=open(f'{S}/{bdir}/covers.html',encoding='utf-8').read()
style=re.search(r'<style>(.*?)</style>',src,re.S).group(1)
style=re.sub(r'@page\{[^}]*\}','',style)
pgs=re.findall(r'<div class="pg"><img src="([^"]+)">(.*?)</div>\s*(?=<div class="pg">|</body>)',src,re.S)
(front_img,front_html),(back_img,back_html)=pgs[0],pgs[1]
T={'ko':('영상 제작 실무 교본','안지아','자료 내려받기'),
   'en':('Video Production: A Practical Textbook','Jia Ahn','Downloads'),
   'de':('Videoproduktion: Ein Praxislehrbuch','Jia Ahn','Downloads'),
   'ru':('Видеопроизводство: практический учебник','Ан Джиа','Материалы для скачивания'),
   'zh':('视频制作实务教程','Jia Ahn','资料下载'),
   'ja':('映像制作 実践テキスト','アン・ジア','資料ダウンロード'),
   'es':('Producción de video: manual práctico','Jia Ahn','Descargas'),
   'it':('Produzione video: manuale pratico','Jia Ahn','Download'),
   'fr':('Production vidéo : manuel pratique','Jia Ahn','Téléchargements')}[lang]
PUB={'ko':'주식회사 도쉼','en':'Doshim Co., Ltd.','de':'Doshim Co., Ltd.','es':'Doshim Co., Ltd.','it':'Doshim Co., Ltd.','fr':'Doshim Co., Ltd.','ru':'«Дошим»','zh':'Doshim株式会社','ja':'株式会社ドシム'}.get(lang,'')
SPINE_BG='#5A1F28'
url='github.com/aixrartdesign-maker/video-production-textbook'
qr=open(f'{S}/cover/qr.svg').read().replace('width="25mm" height="25mm"','width="20mm" height="20mm"')
xb=0; xs=B+W; xf=B+W+spine
CJKF={'zh':'SC','ja':'JP'}.get(lang)
if CJKF:
    SPINE_T=(f'.spine .t{{{{position:absolute;left:0;right:0;top:{B+18}mm;writing-mode:vertical-rl;text-orientation:upright;display:flex;align-items:center;gap:9mm;white-space:nowrap}}}}'
             f'.spine .t span{{{{text-orientation:mixed;white-space:nowrap}}}}'
             f':root{{{{--serif:"Noto Serif CJK {CJKF}",serif;--sans:"Noto Sans CJK {CJKF}",sans-serif}}}}').replace('{{','{').replace('}}','}')
else:
    SPINE_T=f'.spine .t{{position:absolute;left:50%;top:{B+22}mm;transform-origin:0 0;transform:rotate(90deg) translateY(-50%);white-space:nowrap;display:flex;align-items:baseline;gap:9mm}}'
html=f'''<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><base href="file://{S}/{bdir}/"><link rel="stylesheet" href="book.css"><style>
@page{{size:{TW}mm {TH}mm;margin:0}} html,body{{margin:0;width:{TW}mm;height:{TH}mm;overflow:hidden;background:#fff}}
{style}
.pg{{width:{W}mm!important;height:{H}mm!important;position:absolute!important;top:{B}mm;overflow:visible!important;background:none!important;break-after:auto!important}}
.bg{{position:absolute;top:0;height:{TH}mm;overflow:hidden}} .bg img{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;filter:saturate(.6)}}
.spine{{position:absolute;left:{xs}mm;top:0;width:{spine}mm;height:{TH}mm;background:{SPINE_BG}}}
{SPINE_T}
.spine .t b{{font-family:var(--serif);font-weight:600;font-size:{min(15, spine*0.5):.1f}pt;color:#f3efe9;letter-spacing:-.01em}}
.spine .t span{{font-family:var(--sans);font-size:{min(10, spine*0.33):.1f}pt;color:#E8D5D2;font-weight:500}}
.spine .m{{position:absolute;left:0;right:0;bottom:{B+14}mm;height:1.2mm;background:var(--wine)}}
.spine .p{{position:absolute;left:50%;bottom:{B+14}mm;transform-origin:0 100%;transform:rotate(90deg) translate(-100%,50%);white-space:nowrap;font-family:var(--sans);font-size:{min(9, spine*0.3):.1f}pt;font-weight:600;color:#f3efe9;letter-spacing:.02em}}
.fpub{{position:absolute;left:0;right:0;bottom:16mm;text-align:center;font-family:var(--sans);font-size:9.5pt;font-weight:600;color:var(--ink);letter-spacing:.04em}}
.bpub{{position:absolute;right:28mm;bottom:20mm;font-family:var(--sans);font-size:8.5pt;font-weight:600;color:var(--ink);letter-spacing:.03em}}
.qr{{position:absolute;left:28mm;bottom:20mm;display:flex;align-items:flex-end;gap:4mm}}
.qr .bx{{background:#fff;padding:1mm;line-height:0}} .qr p{{margin:0;font-family:var(--sans);font-size:7pt;line-height:1.5;color:var(--ink)}} .qr p b{{font-weight:600}}
</style></head><body>
<div class="bg" style="left:0;width:{B+W}mm"><img src="{back_img}"></div>
<div class="bg" style="left:{xf}mm;width:{W+B}mm"><img src="{front_img}"></div>
<div class="spine"><div class="t"><b>{T[0]}</b><span>{T[1]}</span></div>{('<div class="p">'+PUB+'</div>') if PUB else '<div class="m"></div>'}</div>
<div class="pg" style="left:{B}mm">{back_html}<div class="qr"><div class="bx">{qr}</div><p><b>{T[2]}</b><br>{url.replace("maker/","maker/<br>")}</p></div></div>
<div class="pg" style="left:{xf}mm">{front_html}</div>
</body></html>'''
os.makedirs(f'{S}/cover/out',exist_ok=True)
hp=f'{S}/cover/out/cover_{lang}.html'; open(hp,'w',encoding='utf-8').write(html)
pdf=f'{S}/cover/out/cover_{lang}_raw.pdf'
subprocess.run(['node','-e',f'''const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage();await p.goto('file://{hp}',{{waitUntil:'load'}});await p.evaluate(()=>document.fonts.ready);await p.pdf({{path:'{pdf}',preferCSSPageSize:true,printBackground:true}});await b.close();}})();'''],check=True)
import pikepdf
pt=72/25.4
with pikepdf.open(pdf) as d:
    pg=d.pages[0]; w=float(pg.mediabox[2]); h=float(pg.mediabox[3])
    pg.obj.BleedBox=pikepdf.Array([0,0,w,h]); pg.obj.TrimBox=pikepdf.Array([B*pt,B*pt,w-B*pt,h-B*pt])
    d.docinfo['/Title']=f'Cover {lang.upper()} — spine {spine} mm, {pages} pp'
    d.save(f'{S}/cover/out/cover_{lang}.pdf')
print(lang, pages,'pp | spine',spine,'mm | sheet',TW,'x',TH,'mm | pdf pages',len(pikepdf.open(f"{S}/cover/out/cover_{lang}.pdf").pages), f'| {w/pt:.1f} x {h/pt:.1f} mm')
