from pathlib import Path
import json,os,sys,subprocess as sp,base64
P=Path(__file__).resolve().parent
os.chdir(P)
# The position in this list is the file number under art, snips and site.
entries=[
 ['tiko', 'tiko.', '随手一拍，自成一曲', '口袋鼓机', 'TIKO', 'FF5B27', 'E6FF67', 4.1, 6.32],
 ['zap-01', 'ZAP! 01', '开罐开跳', '零糖气泡饮', 'ZAP-01', '743DF3', 'FFD23A', 6.84, 2.24],
 ['moka-mini', 'MOKA', '晨光小调', '黏土咖啡机', 'MOKA-MINI', '218B70', 'AEF2CF', 2.82, 5.9],
 ['prism-01', 'PRISM', '信号之内', '蓝牙解码器', 'PRISM-01', 'F03C34', 'B9CBF9', 7.7, 5.65],
 ['shanlan', '山岚', '一缕成岚', '智能香薰机', 'SHANLAN', 'A75338', 'DFE7CB', 16.5, 13.6],
 ['melo', 'Melo', '口袋里的唱片机', '音乐播放器', 'Melo', 'FC521A', 'FFB78F', 6.8, 4.33],
 ['nightwave-fm', '夜航 FM', '把城市调成海', '像素收音机', 'NIGHTWAVE', '604EC8', 'D6C4FF', 30, 13.98],
 ['echo', 'ECHO', '回响', '几何变奏', 'ECHO', '304EDB', 'B6D8FF', 0, 10.25],
]
# The order in briefs.json is the order on screen. Keep asset filenames stable.
briefs=json.loads((P/'briefs.json').read_text('utf8'))
ids=[row[0] for row in entries]
order=[ids.index(b['slug']) for b in briefs]
assert sorted(order)==list(range(len(entries))) and len(order)==8
def full(b):
 return b['human']
for n,k in enumerate(order):
 b=briefs[n]
 assert b['human'].strip() and b['reference'].strip(),b['slug']
 entries[k].append(dict(b,number=f'{n+1:02}'))
