from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import sys
folder=Path(sys.argv[1] if len(sys.argv)>1 else 'proof/board')
w=448;h=w*9//16
files=sorted(folder.glob('MOKA_*.png'))
for i in range(0,len(files),15):
    page=Image.new("RGB",(w*3,h*5),'#342524');draw=ImageDraw.Draw(page)
    for j,src in enumerate(files[i:i+15]):
        x=(j%3)*w;y=(j//3)*h
        page.paste(Image.open(src).resize((w,h)),(x,y))
        draw.rectangle((x,y,x+40,y+22),fill='#321e11')
        draw.text((x+5,y+2),str(int(src.stem.split('_')[-1])),fill='white',font=ImageFont.truetype("arialbd.ttf",15))
    page.save(folder/f'sheet{i//15}.jpg',quality=94)
