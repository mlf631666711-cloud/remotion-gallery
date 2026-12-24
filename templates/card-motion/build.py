"""Package into one self-contained HTML file. Run with Python 3.10+."""
from pathlib import Path
import mimetypes, base64,json
root=Path(__file__).resolve().parent
def build():
 html=(root/'index.html').read_text('utf8')
 assets={}
 for f in sorted((root/'media').iterdir()):
  if f.suffix not in ('.webp','.mp4','.mp3'):continue
  mime={'.mp3':'audio/mpeg','.mp4':'video/mp4','.webp':'image/webp'}[f.suffix]
  assets[f.name]='data:'+mime+';base64,'+base64.b64encode(f.read_bytes()).decode()
 html=html.replace('<!-- BUNDLE -->','<script>window.EMBED='+json.dumps(assets,separators=(',',':'))+';</script>')
 for script in ['config','prompts','motion','player']:
  js=(root/(script+'.js')).read_text('utf8')
  html=html.replace('<script src="'+script+'.js"></script>','<script>'+js.replace('</script','<\\/script')+'</script>')
 path=root/'一张卡片，六种用法.html'
 path.write_bytes(html.encode('utf8'))
 return path
if __name__=='__main__':print(build())
