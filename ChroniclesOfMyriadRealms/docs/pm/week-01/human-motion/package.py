"""Assemble Blender frames for local playback. Python with Pillow and Microsoft YaHei."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageChops
import sys
D=Path(__file__).resolve().parent
cache=D.parents[3]/'.godot/testing/d53'
cache.mkdir(parents=True,exist_ok=True)

panels=D/'sheets';panels.mkdir(exist_ok=True)
length={'idle':52,'walk':52,'cut':72,'rise':69,'thrust':60,'sweep':76}
names=dict(zip(length,['静立','行走','挥砍','上挑','刺击','横劈']))
def frame(m,k,c,t):
 path=cache/f'{m}-{k}-{c}-{t:02d}.png'
 assert path.stat().st_mtime>=(D/'Daqianlu-Human.blend').stat().st_mtime, path
 im=Image.open(path).convert('RGB')
 assert im.size==(560,432)
 edge=min(im.crop((0,0,560,2)).getextrema()[0][0],im.crop((0,430,560,432)).getextrema()[0][0],im.crop((0,0,2,432)).getextrema()[0][0],im.crop((558,0,560,432)).getextrema()[0][0])
 assert edge>170,(path,edge)
 return im
def sheets(k):
 for m in ('main','high'):
  for c in (0,1):
   atlas=Image.new('RGB',(8*560,((length[k]+8)//8)*432),(238,231,216))
   for t in range(length[k]+1):atlas.paste(frame(m,k,c,t),(t%8*560,t//8*432))
   atlas.save(panels/f'{m}-{k}-{c}.webp',quality=94,method=3)
 print('Done',k,flush=True)
def reel():
 font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',17)
 bold=ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',20)
 ink='#294943';gold='#b88145'
 frames=[];dur=[]
 for i,k in enumerate(length):
  for t in range(0,length[k],2):
   if k=='idle' and t>=24:break
   pair=Image.new('RGB',(896,404),frame('main',k,0,t).getpixel((0,0)))
   for c in (0,1):
    im=frame('main',k,c,t).resize((448,346),Image.Resampling.LANCZOS)
    pair.paste(im,(448*c,43))
   draw=ImageDraw.Draw(pair)
   draw.line((448,66,448,363),fill='#d5c9b3')
   draw.text((24,23),'白袍  /  宽袖',font=font,anchor='lm',fill=ink)
   draw.text((872,23),'青衣  /  窄袖',font=font,anchor='rm',fill=ink)
   draw.text((448,23),'大千录    ·    '+names[k],font=bold,anchor='mm',fill=ink)
   for j in range(6):
    a=360+30*j
    draw.rectangle((a,392,a+24,394),fill=gold if i==j else '#d8cbb2')
   frames.append(pair.quantize(192,method=Image.Quantize.FASTOCTREE,dither=Image.Dither.NONE))
   dur.append((30,40,30)[t//2%3])
  if k=='walk':
   frames.extend(frames[-26:]);dur.extend(dur[-26:])
  if k not in ('walk','idle'):dur[-1]+=320
  if k=='idle':dur[-1]+=300
 frames[0].save(D/'Pair.gif',save_all=True,append_images=frames[1:],duration=dur,loop=0,optimize=False,disposal=2)
 print('Reel',len(frames),sum(dur))
if __name__=='__main__':
 for k in length:
  if not sys.argv[1:] or k in sys.argv[1:]:sheets(k)
 if not sys.argv[1:] or 'reel' in sys.argv:reel()

