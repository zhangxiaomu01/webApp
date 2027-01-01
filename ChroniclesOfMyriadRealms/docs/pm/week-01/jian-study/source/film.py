from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
from functools import lru_cache
import math,json,sys
out=Path(sys.argv[1]);out.mkdir(exist_ok=True,parents=True)
poses=json.load(open("poses.json"))
spec=[
 ('cut','挥砍','过顶下劈',[0,22,25,30,37,50,72],['持剑','举剑过顶','落步','劈过中线','低位止剑','收脚提剑','回位']),
 ('rise','上挑','沉身撩起',[0,19,25,30,37,51,69],['持剑','沉身引剑','蹬地','自下挑起','高位止剑','沉腕收步','回位']),
 ('thrust','刺击','收肘直送',[0,17,20,25,28,38,60],['持剑','对正剑尖','蹬步','直线伸臂','弓步定势','先收剑','回位']),
 ('sweep','横劈','转腰平扫',[0,21,25,32,41,55,76],['持剑','转肩引剑','踏稳','扫过身前','转腰止剑','屈肘还剑','回位'])]
@lru_cache(None)
def font(n,b=False):
 return ImageFont.truetype('C:/Windows/Fonts/'+('msyhbd.ttc' if b else 'msyh.ttc'),n)
def text(draw,x,y,s,n=17,color='#ecdfbf',bold=False,anchor='lm'):
 draw.text((x,y),s,font=font(n,bold),anchor=anchor,fill=color)
def gradient(w,h):
 im=Image.new('RGB',(w,h));d=ImageDraw.Draw(im)
 for y in range(h):
  k=math.sin(math.pi*y/h)
  d.line((0,y,w,y),fill=(round(22+14*k),round(37+22*k),round(44+23*k)))
 return im
def paste(im,obj,xy):
 im.paste(obj,xy,obj)
def shadow(d,x,y,w,h,clr):
 d.ellipse((x-w,y-h,x+w,y+h),fill=clr)
def body(n,i,top=False):
 p=poses[n][i]
 im=gradient(720,560)
 d=ImageDraw.Draw(im)
 if not top:
  ax,ay=p['orig']
  for r in [71,74]:
   rx=r*p['scale'];ry=rx*math.sin(math.radians(24 if n=='sweep' else 10))
   d.ellipse((ax-rx,ay-ry,ax+rx,ay+ry),outline='#3d5354')
  for u in ['front','rear']:
   x,y=p[u]
   # A contact mark is projected to ground level, not carried up with the foot.
   y=ay+math.sin(math.radians(24 if n=='sweep' else 10))*p['scale']*((28 if u=='front' else -25)*math.sin(math.radians(34 if n=='sweep' else 16))+(12 if u=='front' else -12)*math.cos(math.radians(34 if n=='sweep' else 16)))
   for r,cc in [(1.2,'#213337'),(1,'#18282e'),(.73,'#122126')]:
    shadow(d,x+7,y,19*r*p['scale'],4.5*r*p['scale'],cc)
  paste(im,Image.open(f'{n}/{i}.png'),(0,0))
 else:
  for r in [80,160,224]:
   d.ellipse((320-r,283-r,320+r,283+r),outline='#40575a')
  d.line((48,283,672,283),'#3f5559')
  d.line((320,50,320,516),'#3f5559')
  trail=[s['top']['tip'] for s in poses[n][21:42]]
  d.line([tuple(v) for v in trail],fill='#596661',width=2)
  if 21<i<=46:d.line([tuple(v) for v in trail[:i-20]],fill='#dab06c',width=3)
  obj=Image.open(f'{n}/top{i}.png').resize((720,560),Image.Resampling.LANCZOS)
  paste(im,obj,(0,0))
  text(d,659,260,'前方',15,'#86b7ae',anchor='rm')
 return im
def run(n,title,tag,keys,labels,idx,top=False):
 name=n if not top else 'overhead'
 N=len(poses[n])-1
 frames=[]
 # Avoid browser delays on 10 ms GIF frames, keep all authored poses in the player.
 count=round(N*50/60)
 keep=[round(i*N/count) for i in range(count+1)]
 for f in keys: keep[round(f*count/N)]=f
 assert len(set(keep))==len(keep)
 delays=[20]*count+[440]
 for i in range(N+1):
  im=Image.new('RGB',(720,620),'#122328');b=body(n,i,top);im.paste(b,(0,0))
  d=ImageDraw.Draw(im)
  text(d,26,32,f'0{idx}',18,'#e5b678',True)
  d.line((62,22,62,44),'#ac8552')
  text(d,79,31,title,25,'#fff2d7',True)
  text(d,152,33,tag if not top else '俯视剑路',17,'#92c4b6')
  text(d,691,33,'单手长剑   /   动作研究',15,'#8aa9a6',False,'rm')
  for j,k in enumerate(keys):
   x=28+664*k/N
   d.ellipse((x-3,578-3,x+3,578+3),fill='#749490')
  d.line((28,578,692,578),'#53716e',2);v=28+i*664/N
  d.line((28,578,v,578),'#edc485',2);shadow(d,v,578,4,4,'#fbe3a8')
  stage=0 if i==0 else 1 if i<=keys[1] else 2 if i<=keys[2] else 3 if i<=keys[3] else 4 if i<=keys[4] else 5 if i<N else 6
  text(d,28,600,labels[stage],15,'#f5d497')
  text(d,692,600,f'{i/60:.2f}  /  {N/60:.2f} s',14,'#9bb9b5',False,'rm')
  frames.append(im)
 palette_base=Image.new('RGB',(6*240,4*207))
 for k in range(24):palette_base.paste(frames[round(k*N/23)].resize((240,207)),(240*(k%6),207*(k//6)))
 palette=palette_base.quantize(256)
 gif=[f.quantize(palette=palette,dither=Image.Dither.NONE) for f in (frames[k] for k in keep)]
 gif[0].save(out/f'{name}.gif',save_all=True,append_images=gif[1:],duration=delays,disposal=1,optimize=False,loop=0)
 # Browser step player uses the separate full-colour frames.
 sheet=Image.new('RGB',(720*8,620*math.ceil(len(frames)/8)),'#122328')
 for j,f in enumerate(frames):sheet.paste(f,(j%8*720,j//8*620))
 sheet.save(out/f'{name}.webp',quality=90,method=3)
 print(name,len(frames),sum(delays),flush=True)
def board():
 outim=Image.new('RGB',(1888,1160),'#122328');d=ImageDraw.Draw(outim)
 text(d,37,45,'单手长剑   /   四式关键姿势',30,'#f3e7cf',True)
 text(d,1850,46,'白衣女修    ·    右手持剑    /    60 帧每秒    /    时间单位为秒',18,'#97bbb5',False,'rm')
 for row,(n,title,tag,keys,labels) in enumerate(spec):
  y=91+row*260
  text(d,32,y+79,'0'+str(row+1),20,'#e2b470',True)
  text(d,29,y+117,title,27,'#fff3d7',True)
  text(d,30,y+156,f'{keys[-1]/60:.2f} s',16,'#a8c8c0')
  for idx,f in enumerate(keys):
   x=116+idx*249
   im=body(n,f)
   outim.paste(im.resize((245,191),Image.Resampling.LANCZOS),(x,y))
   if idx==3:d.line((x,y+191,x+245,y+191),'#ddaf6d',3)
   text(d,x+8,y+215,labels[idx],18,'#f3cc85' if idx==3 else '#d8e0db',idx==3)
   text(d,x+236,y+215,f'{f/60:.2f}',16,'#a4bfb8',False,'rm')
 text(d,31,1130,'金线标出主要发力姿势。横劈另附同步俯视，便于对照剑尖的水平弧线。',17,'#9dbbb5')
 outim.save(out/'keys.png')
 outim.resize((1180,725)).save('board.jpg',quality=95)
 json.dump(spec,open(out/'keys.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
if __name__=='__main__':
 board()
 if 'board' not in sys.argv:
  for j,s in enumerate(spec):run(*s,j+1)
  run(*spec[-1],4,True)
