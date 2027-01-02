"""Assemble the three D67 native-render reference cards without changing the originals."""
import sys,json
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parent
out=ROOT/sys.argv[1]
preview=ROOT.parents[2]/'.godot/testing/d67art'
preview.mkdir(parents=True,exist_ok=True)
images=['玉簪披发','中分直披','侧分披肩','半束高髻','低束散发','云鬓侧披','高马尾','低马尾','短束冲天','双高束','双低束','节束长尾','道髻','低盘髻','双环髻','飞天髻','偏云髻','螺髻','单长辫','双垂辫']
font=lambda s,b=False: ImageFont.truetype('C:/Windows/Fonts/msyh'+('bd' if b else '')+'.ttc',s)
for view,title in [('front','正面'),('angle','斜侧'),('back','背面')]:
    page=Image.new('RGB',(1492,1890),'#f8f3e8')
    dr=ImageDraw.Draw(page)
    def text(x,y,label,sz,color='#293a37',bold=False,anchor='lm'):
        dr.text((x,y),label,color,font(sz,bold),anchor=anchor)
    text(26,50,'白芦津    /    二十式发型',36,bold=True)
    text(1468,52,f'{title}    ·    女修 F01    /    清和    /    月白',23,'#695c4a',anchor='rm')
    for i,label in enumerate(images):
        x,y=26+i%5*290,104+i//5*440
        key=f'H{i+1:02}'
        tile=Image.open(out/view/(key+'.png')).convert('RGB')
        page.paste(tile.resize((280,381),Image.Resampling.LANCZOS),(x,y))
        text(x+5,y+405,key,21,'#965132',True)
        text(x+71,y+404,label,23,'#203730',True)
    page.save(out/(view+'.png'))
    page.resize((895,1134),Image.Resampling.LANCZOS).save(preview/(sys.argv[1]+'-'+view+'.png'))
