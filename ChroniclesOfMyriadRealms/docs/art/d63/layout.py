"""Run with Python + Pillow after render.py. The four Blender views are placed at 1:1."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

out=Path(__file__).resolve().parent
tiles=out.parents[2]/'.godot/testing/d63art'
paper=Image.new('RGB',(1696,795),'#faf6ec')
draw=ImageDraw.Draw(paper)
ink='#322e2a'
grey='#686054'
cinnabar='#9c432c'
jade='#2c625e'
rule='#c5b89d'
def line(start,end,color=rule):
    draw.line((start,end),fill=color,width=1)
def label(x,y,text,sz,color=ink,bold=False,anchor='lm'):
    f=ImageFont.truetype('C:/Windows/Fonts/'+('msyhbd' if bold else 'msyh')+'.ttc',sz)
    draw.text((x,y),text,font=f,fill=color,anchor=anchor)
label(45,49,'白芦津女修 · 下颌对照',35,ink,True)
label(1651,50,'清和眉眼     /     月白     /     正交俯视 20°',23,grey,anchor='rm')
line((45,92),(1651,92))
for i,hair in enumerate((1,13)):
    x=42+i*820
    label(x+396,132,('H01   原额发','H13   露额')[i],26,ink,True,'mm')
    draw.rectangle((x,167,x+791,672),fill='#eee9dc')
    for mode in (0,1):
        view=Image.open(tiles/f'H{hair:02}-0-{mode}.png').convert('RGBA')
        pos=x+396*mode
        paper.paste(view,(pos,167),view)
        label(pos+198,703,('D61   原版','D63   短圆试形')[mode],23,(grey,jade)[mode],True,'mm')
line((45,735),(1651,735))
label(45,762,'从下巴最低点向上量头高的 10%，该处宽度占最大脸宽的比例由 52.8% 增至 70.0%。',21,grey)
label(1651,762,'静态试样   /   未定稿',21,cinnabar,True,'rm')
paper.save(out/'Compare.png')

