"""Build the self-contained offline page and the shareable prompt sheet."""
from project import *

online='--web' in sys.argv
def data(path,mime):
 if online:return 'src/'+path
 return 'data:'+mime+';base64,'+base64.b64encode(Path(path).read_bytes()).decode()
def read(n):
 return Path(n).read_text('utf-8-sig')
def js(t):
 return json.dumps(t,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')

items=[]
prompts=[]
references=[]
for i in order:
 row=entries[i]
 b=row[-1]
 body=full(b)
 prompts.append(f"## {b['number']}　{b['style']} · {b['title']}\n\n{body}")
 references.append(f"## {b['number']}　{b['style']} · {b['title']}\n\n{b['reference']}")
 items.append(dict(slug=row[0],title=b['title']+' · '+row[2],style=b['style'],prompt=body,reference=b["reference"],
     clip=data(f'site/{i}.mp4','video/mp4'),
     cover=data(f'site/cover{i:02}.webp','image/webp'),
     pullV=data(f'site/pullV{i:02}.webp','image/webp'),
     pull=data(f'site/pull{i:02}.webp','image/webp')))
resources='const items='+js(items)+',signatureURL='+js(data('art/signature.png','image/png'))+',song='+js(data('out/score.mp3','audio/mpeg'))+',vert='+js(read('quad.vert'))+',frag='+js(read('layer.frag'))+';'
html=read('stage.html').replace('/* RESOURCES */',resources).replace('/* CODE */',read('motion.js')+'\n'+read('player.js'))
html=html.replace('</body>',read('tools.html')+'</body>')
target=P.parent/('index.html' if online else '提示词展播.html')
target.write_bytes(html.encode())
print(target,target.stat().st_size)
(P.parent/'八部作品人工提示词.md').write_bytes(('# 8 条人工提示词\n\n每条正文都可以独立测试。对应成片的镜头、声音和网页实现见[拆解提示词](八部作品拆解提示词.md)。\n\n'+'\n\n---\n\n'.join(prompts)+'\n').encode())

(P.parent/'八部作品拆解提示词.md').write_bytes(('# 八部作品拆解提示词\n\n'+'\n\n---\n\n'.join(references)+'\n').encode())
