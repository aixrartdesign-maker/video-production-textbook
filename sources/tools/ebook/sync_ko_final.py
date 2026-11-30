import re,sys
# 1) remove scene-light dictionary from translated feature_lighting; 2) add publisher to build_ml covers
d=sys.argv[1]
f=d+'/feature_lighting.html'; t=open(f,encoding='utf-8').read()
if 'id="f-lt-dict"' in t:
    s=t.find('<!-- ---------- scene-light dictionary (v10)'); e=t.find('</section>',t.find('id="f-lt-dict"'))+len('</section>')
    t=t[:s]+t[e:].lstrip('\n')
    word=re.search(r'<section class="page brk" id="f-lt-setups">\s*<h2 class="spread-title"><small>([^<]*?)04</small>',t).group(1)
    t=re.sub(r'(<small>'+re.escape(word)+r')0([67])(</small>)',lambda m:m.group(1)+'0'+str(int(m.group(2))-1)+m.group(3),t)
    plate=re.search(r'<figcaption><b>([^<]*?)LT-4</b>',t).group(1)
    t=t.replace(f'<b>{plate}LT-9</b>',f'<b>{plate}LT-5</b>')
    open(f,'w',encoding='utf-8').write(t); print(d,'dict removed', re.findall(r'<small>'+re.escape(word)+r'0\d</small>',t))
else: print(d,'no dict')
