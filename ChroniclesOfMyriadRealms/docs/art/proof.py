# QA-only static composition for art review. Gameplay is in src/, not drawn here.
from pathlib import Path
from PIL import Image, ImageDraw
from random import Random
here=Path(__file__).parent;out=here.parents[1]/'assets'/'demo'
rng=Random(94)
spec={
 (192,256):'hero npc1 npc2 npc3 npc4 npc5 npc6 bandit child',
 (36,36):'field levee crag breach debris',
 (144,36):'bank grass dirt stone ditch water',
 (54,72):'rock lamp reeds crops shroud grave',
 (108,108):'tree pine bamboo',
 (288,180):'alchemy inn granary hall rubble',
 (180,108):'bridge wreck',
 (36,90):'boat',
 (24,24):'town sect'
}
g={}
for size,names in spec.items():
 for n in names.split():
  with Image.open(out/(n+'.png')) as f:
   assert f.mode=='RGBA' and f.size==size,(n,f.size)
   assert f.getbbox(),n
   g[n]=f.copy()
   if size==(192,256):
    for x in range(4):
     for y in range(4):
      frame=f.crop((48*x,64*y,48*x+48,64*y+64))
      assert frame.getbbox() and frame.getbbox()[-1]<=62,(n,x,y)
print('Validated',len(g),'RGBA sprites, 144 character frames')
p=Image.new('RGBA',(1080,648))
def put(n,x,y,i=None,j=None,off=(0,0)):
 v=g[n]
 if i is not None:
  if j is not None:v=v.crop((i*48,j*64,i*48+48,j*64+64))
  else:v=v.crop((i*36,0,i*36+36,36))
 p.alpha_composite(v,(int(x*36)+off[0],int(y*36)+off[1]))
for y in range(18):
 for x in range(30):
  n='grass' if x in (0,1,10,11,17,18,19,29) or y in [0,17] else 'stone'
  if y in [8,9]:n='stone'
  if x in (13,14,15):n='water'
  if x==20 and y>=4 or y==4 and 16<=x<21:n='ditch'
  if x<5 and y in (6,7) or x>=25 and y in (8,9):n='field'
  put(n,x,y,rng.randrange(4) if n!='field' else None)
  if x==13:put('bank',x,y,0)
  if x==15:put('bank',x,y,2)
for n,x,y in [('alchemy',2,1),('hall',21,1),('inn',2,11),('granary',21,11)]:
 p.alpha_composite(Image.new('RGBA',(287,180),(12,10,15,69)),(x*36+6,y*36+8))
 put(n,x,y)
for q in [('bridge',12,8),('boat',13,13),('bamboo',10,0),('pine',10,4),('tree',10,11),('pine',17,11),('bamboo',16,5),('tree',17,1),('levee',16,4),('crag',18,4)]:put(*q)
for x,y in [(13,2),(15,4),(13,6),(15,12),(15,16)]:put('reeds',x,y,off=(-7,-20))
for x in [12,16]:
 for y in [8,10]:put('lamp',x,y,off=(-9,-39))
for y in [2,3,4]:put('crops',1,y,off=(-9,-41))
for i,(x,y) in enumerate([(9,9),(24,14),(2,6),(6,4),(10,7),(17,12),(6,14),(24,4),(27,10),(10,3)]):
 put('npc'+str(1+i%6),x,y,0,i%4,(-6,-38))
for x,y in [(4,8),(11,15),(24,7)]:put('bandit',x,y,0,0,(-6,-38))
put('hero',11,9,0,1,(-6,-38))
p.convert('RGB').save(here/'proof.png')

