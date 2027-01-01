# Original sprite art for the Bailujin prototype. Run from any directory with Pillow.
from PIL import Image,ImageDraw,ImageColor
from pathlib import Path
import random as r,math as m
here=Path(__file__).parent; out=here.parents[1]/'assets'/'demo'
rand=r.randint; choice=r.choice
def init(w,h):
 global im,d
 im=Image.new('RGBA',(w,h));d=ImageDraw.Draw(im)
def save(n,i=None): (i or im).save(out/(n+'.png'),compress_level=9)
def col(c): return '#'+c if type(c)==str else c
def rec(x,y,w,h,c,o=None): d.rectangle((x,y,x+w-1,y+h-1),col(c),col(o))
def el(x,y,a,b,c,o=None):d.ellipse((x-a,y-b,x+a,y+b),col(c),col(o))
def ln(c,*p,w=1):d.line(p,col(c),w)
def pg(c,*p,o=None):d.polygon(p,col(c),col(o))
def dot(x,y,c):d.point((x,y),col(c))
def tint(c,v):
 if type(c)==str:c=ImageColor.getrgb(col(c))
 return tuple(max(0,min(255,x+v)) for x in c[:3])
def glow(x,y,a,b,c):
 g=Image.new('RGBA',im.size); gd=ImageDraw.Draw(g)
 for j in range(a,0,-1):
  k=int(j*b/a)
  gd.ellipse((x-j,y-k,x+j,y+k),(*tint(c,0),int(125*(1-j/a)**2)))
 im.alpha_composite(g)
def part(i,step,side):
 init(48,64);rear=side==2; prof=side==1; cast=step==3
 a=[0,-1,-1,0][step]; v=[0,-1,1,0][step]; K='211921'; M='393039'; F='ffdbb1'; S='ce896d';G='ebbc5b'
 P=['eae5d9','5898a4','aa7177','8376a0','b18c59','829865','586a85'][i]
 B=tint(P,-42); C=tint(P,-80); H=tint(P,22); A='ba392b' if not i else C
 Y='999697' if i==6 else '33272a';Z=tint(Y,28)
 el(24,59,11,2,(24,15,20,84))
 for j in (-1,1):
  x=24+(j*5 if not prof else j*(4 if v else 1)); y=58+j*v
  rec(x-2,y-4,5,6,K);rec(x-1,y-3,3,4,'745040');ln('efc998',x-1,y,x+1,y)
 if not i and not cast:
  ln(K,12,25,33,48,w=4);ln('805046',12,25,33,48,w=2);ln(G,12,25,13,26,w=2);ln(K,15,34,21,28,w=3);ln(G,15,34,21,28)
 if (not i or i==2) and (prof or rear):pg(Y,21,22,12,28,10+v,44,14,41,18,46,23,29,o=K)
 pg(P,18,29+a,29,29+a,29,39,34+v,54,28,56,21,56,14+v,54,19,39,o=K)
 pg(B,19,42,21,48,18,54,15+v,53);pg(B,27,41,33+v,53,29,55)
 pg(H,24,41,26,53,21,54);ln(C,16+v,52,22,54,31+v,52);ln(B,23,42,21,53)
 if not rear:
  pg(F,20,28,24,35,28,28)
  ln(C,19,29,24,36,29,29,w=2);ln(H,18,30,23,37,29,30)
  ln(K,29,30,22,39);ln(G,30,30,23,39)
 rec(18,38,12,4,'5b3525',K);ln(A,19,39,28,39);el(24+prof*4,40,2,2,G,'805638');dot(24+prof*4,40,H)
 if not i:
  x=27 if not prof else 19
  path=[x,40,x+(3 if not prof else -4),46,x+(10 if not prof else -11),50+v,x+(12 if not prof else -16),54+v*2]
  ln(K,*path,w=4);ln(A,*path,w=2);ln('f26036',*path)
  ln('4d7f72',25,42,25,46,w=2);dot(25,42,G)
 for j in [1,-1]:
  if prof and j==1:continue
  x=24+j*6-(3 if prof else 0);b=x+j*3+(v*3 if prof else 0);y=43+j*v+a
  if cast and (j==1 or prof):
   pg(P,x,31,40,33,37,42,x,38,o=K);ln(B,x,37,36,40,39,34)
   el(40,35,2,2,F,K)
   if not i:ln(K,37,38,46,26,w=3);ln('ecfcff',39,35,46,26);ln(G,38,30,44,34,w=2)
   continue
  el(b,y,2,2,F,K);pg(P,x,30+a,b+j*3,y-3,b,y,b-j*4,y-3,x-j*2,35,o=K)
  ln(B,x,33,b+j*2,y-4,b,y-1);ln(C,b+j*2,y-5,b,y-2,b-j*3,y-4)
  dot(b,y-3,G)
 x=24+prof*2;y=21+a
 el(x,y,9,10,Y,K);el(x-1,y-11,5,5,Y,K);ln(Z,x-4,y-12,x-2,y-14,x,y-14)
 ln(K,x-6,y-9,x+5,y-11,w=3);ln(G,x-6,y-9,x+5,y-11);el(x-5,y-9,2,1,'88c8b8',K)
 if rear:
  pg(Y,x-5,y-5,x+6,y-6,x+4,y+6,x+2,y+14,x-4,y+11,o=K);ln(Z,x-3,y-3,x-3,y+6,x,y+10)
 else:
  u=x+prof*2
  el(u,y+2,7,7,S,K);el(u,y+3,6,5,F)
  for e in ([u+3] if prof else [u-3,u+3]):
   rec(e-1,y+2,2,3,K);dot(e-1,y+2,'695048');ln(M,e-2,y,e,y);ln('f1a480',e-1,y+5,e,y+5)
  dot(u+prof*4,y+6,'a95c47')
  pg(Y,x-8,y+3,x-8,y-4,x,y-8,x+7,y-5,x+8,y,x+4,y-3,x+3,y,x,y-3,x-2,y+1,x-3,y-2,x-6,y+4,x-6,y+7,o=K)
  ln(Z,x-6,y-3,x-3,y-6,x-2,y-6);ln(Z,x+1,y-6,x+4,y-4)
  if i==6:pg('d7d2c7',u-4,y+6,u+4,y+6,u,y+16,o=M)
 if i==4:
  pg('ae7038',x-13,y,x-2,y-12,x+2,y-12,x+13,y,x+6,y+2,x-7,y+2,o=K)
  for j in range(-9,10,3):ln('dca656',x,y-10,x+j,y)
  ln('ebbe75',x-11,y,x+11,y)
 return im
for i in range(7):
 sheet=Image.new('RGBA',(192,256))
 for s in range(4):
  for step in range(4):
   cell=part(i,step,1 if s==3 else s)
   sheet.paste(cell if s!=3 else cell.transpose(Image.Transpose.FLIP_LEFT_RIGHT),(step*48,s*64))
 save('npc'+str(i) if i else 'hero',sheet)

def grain(x,y,w,h,n=5):
 for i in range(w*h//2):
  a=x+rand(0,w-1);b=y+rand(0,h-1)
  if 0<=a<im.width and 0<=b<im.height:
   p=im.getpixel((a,b))
   if p[3]==255:dot(a,b,tint(p,rand(-n,n)))
def brick(x,y,w,h,c):
 rec(x,y,w,h,c,tint(c,-23));ln(tint(c,18),x+1,y+h-2,x+1,y+1,x+w-2,y+1)
 ln(tint(c,-10),x+1,y+h-2,x+w-1,y+h-2)
 for _ in range(w*h//29):
  a=x+rand(2,w-3);b=y+rand(2,h-3);ln(tint(c,rand(-12,10)),a,b,a+rand(0,2),b)
def tuft(x,y,p='9d9f53'):
 for i in range(5):
  a=x+rand(-3,3);b=y+rand(-2,1);ln(tint(p,-46),a,b,a+1,b);ln(tint(p,rand(-25,25)),a,b-1,a+rand(-2,2),b-rand(2,4))
def tile(n,i):
 init(36,36);r.seed(n+str(i));c=dict(grass='707343',water='184849',ditch='836d55',dirt='a68e6e',field='6f5138',stone='948e86').get(n)
 if c:rec(0,0,36,36,c)
 if n=='stone':
  for y in range(0,36,18):
   for x in range(-y,36,36):
    brick(x,y,36,18,tint(c,rand(-4,5)))
  if i==3:
   for _ in range(13):
    x=rand(8,25);y=rand(16,19)
    dot(x,y,choice(['767749','6b693f','a9a354','969455']))
  if i==1:
   for _ in range(9):el(rand(24,35),rand(3,10),1,1,tint(c,rand(-9,8)))
  if i==2:ln('7d7974',0,3,4,7,4,10,6,11)
 elif n=='water':
  for j in range(44):
   x=rand(0,35);y=rand(0,35)
   ln(tint(c,rand(-6,9)),x,y,x+rand(2,7),y)
  if i==1:
   ln('478182',8,10,12,10);ln('3c7376',13,9,16,9);dot(5,11,'569a96')
 elif n=='bank':
  for y in [0,18]:
   rec(0,y,10,18,'143937');rec(0,y,8,18,'423e39');brick(-1,y+3,8,16,'6e6b60');brick(-1,y,9,17,tint('999587',rand(-5,5)))
  if i%2:tuft(1,14)
  grain(0,0,8,36,11)
  return im.rotate(-90*i)
 else:
  for _ in range(45):
   x=rand(0,35);y=rand(0,35)
   el(x,y,rand(1,4),rand(0,2),tint(c,rand(-11,12)))
  if n=='grass':
   for _ in range(3+i):tuft(rand(1,34),rand(3,35),'91914b')
  if n=='field':
   for y in range(0,36,12):
    ln('4a3527',0,y+11,35,y+11,w=3);ln('aa764c',0,y+3,35,y+3,w=2)
    for x in range(5,36,12):
     tuft(x,y+8,'99a24c');tuft(x+1,y+7,'b6b351')
  if n in ['dirt','ditch']:
   for _ in range(4):
    x=rand(3,32);y=rand(3,32);el(x,y,rand(1,3),1,tint(c,-18));ln(tint(c,22),x-1,y-1,x,y-1)
 grain(0,0,36,36,10 if n!='water' else 5)
 return im
for n in ['grass','stone','dirt','ditch','water','field','bank']:
 sheet=Image.new('RGBA',(144,36))
 for i in range(4):sheet.paste(tile(n,i),(i*36,0))
 save(n,sheet if n!='field' else sheet.crop((0,0,36,36)))

K='302420';W='95623d';U='cf9860';G='e6bb73';D='583a2b'
def wood(x,y,w,h,c=W):
 rec(x,y,w,h,c,K);ln(tint(c,32),x+1,y+h-2,x+1,y+1,x+w-2,y+1)
 if w>h:
  for j in range(w*h//28):
   a=rand(2,w-3);b=rand(2,h-3);ln(tint(c,rand(-19,17)),x+a,y+b,x+min(a+rand(1,9),w-2),y+b)
 else:
  for j in range(w*h//30):
   a=rand(2,w-3);b=rand(2,h-3);ln(tint(c,rand(-14,14)),x+a,y+b,x+a,y+min(b+rand(1,8),h-2))
def post(x,y):
 wood(x,y,10,26,'795137');wood(x-1,y-1,12,8,'b08053');rec(x+2,y+1,6,4,'916344','c89563');rec(x+4,y+2,2,2,'b18057')
def lantern(x,y):
 el(x+1,y+1,9,3,(38,24,21,89))
 wood(x-5,y-6,11,7);wood(x-2,y-24,5,22,'87502c')
 rec(x-6,y-32,13,15,D,K);rec(x-4,y-30,9,10,'ffeab1','ffb347');rec(x-2,y-29,5,7,'fffcde');ln('bb6930',x-3,y-30,x-3,y-21)
 pg('574541',x-8,y-31,x-3,y-35,x+3,y-35,x+8,y-31,o=K);ln(G,x-7,y-31,x+7,y-31);el(x,y-36,2,2,G,K)
 glow(x,y-25,38,38,'ffb449')
def bridge():
 init(180,108); r.seed(59)
 rec(3,40,176,58,(5,15,20,87))
 for x in [33,84,135]:
  for y in (74,85):brick(x-2,y,18,10,'6c6c66')
 rec(4,32,172,55,D,K)
 for x in range(6,175,8):
  wood(x,34,9,42,tint('a67a55',rand(-8,9)))
  for y in (40,70):dot(x+3,y,K)
 for y in (25,73):
  rec(3,y+10,174,8,K)
  wood(4,y+10,172,6)
  for x in range(8,170,12):wood(x,y,5,13,'704c38')
  wood(4,y,172,6,'a36e44')
  for x in (3,33,84,135,167):post(x,y-7)
 grain(0,0,180,108,6);save('bridge')
bridge()
init(54,72);lantern(27,60);save('lamp')
def vase(x,y,c='c9c7ba',h=6):
 el(x+1,y,6,2,'503930');el(x,y-h,h-1,h,c,K)
 el(x+1,y-h,h-3,h-1,tint(c,-28));ln(tint(c,40),x-2,y-h-3,x-3,y-h)
 rec(x-3,y-h*2-2,7,4,c,K);ln(tint(c,-55),x-1,y-h*2-1,x+1,y-h*2-1)
 if c=='c9c7ba':ln('4b6580',x-3,y-h+1,x,y-h-1,x+2,y-h+1,x+4,y-h-1)
def table(x,y,w,h):
 rec(x+3,y+6,w,h+6,'654832')
 for j in [x+1,x+w-6]:wood(j,y+8,6,h+2,D)
 wood(x,y,w,h+4,'694127');wood(x-1,y-2,w+2,h+1,'a47249')
def sack(x,y):
 pg('bd905d',x-11,y,x-8,y-8,x-10,y-14,x+9,y-14,x+8,y-8,x+11,y,x+8,y+3,x-8,y+3,o=K)
 el(x,y-8,9,5,'d6b481');ln('a3764f',x-9,y-10,x-5,y-8,x-8,y-4);ln('efcc90',x-7,y-11,x,y-13,x+8,y-11)
 ln('936347',x-8,y-3,x+6,y-3)
def apothecary(x,y):
 wood(x,y,85,45,D)
 for a in range(x+1,x+80,12):
  for b in range(y+3,y+41,10):
   wood(a,b,12,10,tint('845236',rand(-8,7)));el(a+6,b+5,2,2,G,D);dot(a+6,b+5,'7c5731')
 wood(x-2,y-4,89,9)
def shelf(x,y):
 wood(x,y,68,46,D);rec(x+3,y+4,62,38,'422e26')
 for j in (y+20,y+40):
  wood(x+3,j,62,5,'885938')
  for a in range(9,64,13):vase(x+a,j,choice(['c9c7ba','c9c7ba','a36440','778588']),rand(5,7))
 wood(x-1,y-4,70,8)
def furnace(x,y):
 for a in (x-14,x+14):
  ln(K,a-2,y-16,a,y-3,w=6);ln('75634b',a-2,y-16,a,y-3,w=3)
  el(a,y-3,4,2,'866d46',K)
 el(x,y-18,20,16,'3e3830',K)
 el(x,y-20,19,14,'78684b',K);el(x,y-17,17,9,'524930')
 rec(x-9,y-18,19,12,'271713',K);rec(x-7,y-15,15,8,'a73510')
 for a in range(x-6,x+6,3):
  h=rand(4,10);pg('ff8320',a-3,y-8,a,y-h-7,a+3,y-8);ln('ffed60',a,y-7,a+1,y-h//2-7,w=2)
 for a in (-1,1):
  ln(K,x+a*17,y-22,x+a*23,y-29,x+a*23,y-42,x+a*28,y-43,w=5)
  ln('957b4b',x+a*17,y-22,x+a*23,y-29,x+a*23,y-42,x+a*28,y-43,w=3)
 el(x,y-30,21,9,'967e53',K)
 for j in range(18,4,-3):el(x,y-32,j,j//2,'695c47','ad9564')
 for j in range(-15,17,6):el(x+j,y-29+(17-abs(j))//4,2,1,'574936','cfb06c')
 el(x,y-36,6,4,'736343',K);el(x,y-41,4,5,'806747',K);dot(x-2,y-43,G)
 glow(x,y-11,40,33,'ff7927')
def bed(x,y):
 wood(x,y,44,56,D);wood(x+2,y+1,40,51,W)
 rec(x+3,y+2,38,46,'c9b69c',K);rec(x+9,y+4,26,8,'f0e0c2','a78c72')
 rec(x+3,y+16,38,35,'4d6780',K);rec(x+4,y+18,36,29,'627e93');rec(x+4,y+17,36,7,'95a4b0')
 ln('496680',x+6,y+25,x+6,y+48);ln('84a0aa',x+8,y+26,x+8,y+47)
def shade(n):
 # Directional occlusion around walls and pools of fire light.
 lamps=[(22,135,58,52),(265,135,58,52)]
 if n=='alchemy':lamps.append((211,114,69,71))
 if n=='inn':lamps.extend([(30,72,49,45),(194,90,52,38)])
 pix=im.load()
 for y in range(180):
  for x in range(288):
   rr,gg,bb,aa=pix[x,y]
   if aa==0:continue
   falloff=(max(0,1-min(x,288-x)/61)**2 +max(0,1-y/74)**2+max(0,1-(180-y)/45)**2)
   q=1-.17*falloff-.07
   if y>28 and (y<39 or x<18):q-=.13
   if y>34 and x<14:q+=.1
   if n=='alchemy' and 66<=y<=72 and 25<=x<=267:q-=.12
   lit=0
   for a,b,radius,energy in lamps:
    dist=m.hypot(x-a,y-b)
    lit+=energy*max(0,1-dist/radius)**2
   if n=='hall' and m.hypot(x-144,(y-109)*1.25)<45: q+=.09
   pix[x,y]=(int(rr*q+lit*1.1),int(gg*q+lit*.62),int(bb*(q+.04)+lit*.2),aa)
def scene(n):
 init(288,180);r.seed(n);rec(1,2,287,178,'564e45',K)
 for y in range(4,176,14):
  if n in ('alchemy','inn'):
   rec(6,y,274,14,tint('987557',rand(-4,4)),'73573f')
   for x in range(y*7%61,281,61):ln('7b593c',x,y,x,y+12)
  else:
   for x in range(0,288,18):
    brick(x,y,18,14,tint('a4988c',rand(-4,4)))
 rec(7,24,274,10,'735441' if n in ('alchemy','inn') else '756d62')
 wood(5,3,278,26,'764f32');wood(4,2,280,10,'53392a')
 for x in [3,274]:
  wood(x,3,11,168,'5d4735');wood(x-2,3,6,168,'473d34')
 if n=='alchemy':
  shelf(23,19);apothecary(101,18);shelf(196,19)
  table(37,93,90,21);vase(48,108)
  for x,c in [(60,'ad5031'),(80,'9d9e52')]:
   wood(x,96,18,13,D)
   for _ in range(32):dot(x+rand(2,15),rand(98,106),tint(c,rand(-29,30)))
  rec(103,94,18,13,'ebe1c2',D)
  for x in range(106,120,3):ln('825c44',x,96,x,rand(100,104))
  for x in (185,202,219):brick(x,112,17,15,'857568')
  furnace(211,125)
 elif n=='granary':
  for x in (23,111,199):
   table(x,43,65,19)
   for j in range(3):
    for k in range(3):sack(x+11+j*21,32+k*11)
  for x in (38,66,94):
   for y in (90,111):
    rec(x-11,y-3,22,20,W,K);el(x,y+12,11,5,W,K);el(x,y-1,11,7,U,K);el(x,y-1,9,5,'e6b965',D)
    for _ in range(25):dot(x+rand(-7,7),y+rand(-3,3),'ffe296')
    for b in (5,11):ln('463326',x-10,y+b,x+10,y+b,w=2)
  wood(170,109,88,5);wood(170,96,56,21);sack(183,103);sack(206,103)
  for x in (183,213):
   el(x,117,9,9,D,K);el(x,117,7,7,'5e402a',U)
   for a in range(4):
    i=int(7*m.cos(a*m.pi/4));j=int(7*m.sin(a*m.pi/4));ln(U,x-i,117-j,x+i,117+j)
   el(x,117,2,2,U,K)
 elif n=='inn':
  wood(191,20,10,130,D)
  bed(215,22);bed(215,93)
  for x in [48,121]:
   for y in [51,108]:
    table(x,y,33,24)
    for a in (x-12,x+36):wood(a,y+5,10,15)
    vase(x+11,y+15);el(x+24,y+9,6,4,'ece2c9',K);el(x+24,y+9,4,2,'ad572e')
 elif n=='hall':
  for x in [25,207]:
   wood(x,36,52,29,D)
   for a in range(x+10,x+50,16):
    rec(a-2,25,5,36,'b9cec7',K);rec(a-4,32,9,4,G,K);rec(a-1,22,3,10,'684328',K)
   wood(x-2,49,56,6)
   for y in (81,105,129):wood(x+10,y,30,19,'cda86c')
  rec(109,21,71,30,'cebf9f',D)
  for x in range(112,160,7):
   pg(choice(['806f58','998a71','635947']),x,46,x+10,rand(28,44),x+17,46)
  table(111,57,66,11);vase(120,64);vase(167,64)
  for a in (26,30,36):el(144,109,a,a*0.72,None,'9cf5de')
  for i in range(8):
   x=int(13*m.cos(i*m.pi/4));y=int(10*m.sin(i*m.pi/4));el(144+x,109+y,8,6,None,'a2e9d6')
  glow(144,109,45,33,'50d7c9')
 for x in [3,180]:
  wood(x,162,105,16);wood(x,158,105,9,'604433')
 for x in (2,98,179,273):
  wood(x,155,12,24,'604938');wood(x-1,154,14,9,'805f40')
 for x in (22,265):lantern(x,160)
 for y in (162,168,174):brick(110,y,68,6,'ae9d89')
 if n=='inn':
  for x,y in [(30,98),(194,116)]:lantern(x,y)
  for x,y in [(135,68),(61,125),(61,68),(135,125)]:
   for i in range(3):
    k=x-8+8*i;l=y-21-3*(i%2)
    ln('53623a',x,y-9,k,l);el(k,l,2,1,'fffadc');dot(k,l,'e2c15e')
  wood(80,8,45,18,'6e422e')
  for x in (87,97,107,117): el(x,17,2,3,'dac273',D)
 if n=='alchemy':
  rec(187,56,7,17,D,K)
  pg('a87336',186,59,190,53,195,57,194,69,186,69,o=K)
  rec(188,58,5,9,'ffbc52');ln('fff2b5',190,58,190,65)
  for x in (125,130):
   ln(K,x,105,x+2,86)
   el(x+2,86,2,2,'f4e4d2','815a4a')
  vase(128,107)
 if n=='hall':
  for x in (109,177):
   for i in range(-1,2):
    ln('53623a',x,60,x+i*5,44+i*2);el(x+i*5,44+i*2,2,2,'fff6de')
   vase(x,62)
 shade(n)
 grain(0,0,288,180,8);save(n)
for n in ('alchemy','granary','hall','inn'):scene(n)

def rock(x,y,s):
 pts=[(-1,0),(-.8,-.7),(-.2,-1),(.45,-.9),(.95,-.2),(.9,.25),(.33,.37),(-.56,.28)]
 p=[(x+int(i*s),y+int(j*s)) for i,j in pts]
 pg('716e67',*p,o='45423f')
 pg('9d9a90',*p[1:4],(x+s//4,y-s//3),(x-s//2,y-s//4))
 pg('5d5a57',p[3],p[4],p[5],p[6],(x+s//2,y))
 pg('85837a',p[0],p[1],(x-s//2,y-s//4),p[7])
 ln('bbb4a1',*p[1:4])
 for _ in range(s):
  dot(x+rand(-s//2,s//2),y-rand(0,s//2),choice(['848079','686661','a49e8a']))
def leaves(x,y,a,b,c,n=100):
 el(x,y,a-1,b-1,tint(c,-47),'443720')
 for j in range(n):
  v=r.random()*6.28;w=m.sqrt(r.random())
  u=int(a*m.cos(v)*w);h=int(b*m.sin(v)*w)
  X=x+u;Y=y+h
  l=tint(c,int(-35*h/b)+rand(-26,24)-10)
  el(X,Y,rand(1,4),rand(1,3),tint(l,-22))
  ln(l,X-1,Y+1,X,Y-1,X+2,Y-1,w=2)
  dot(X-1,Y-1,tint(l,24))
def tree(t):
 init(108,108);r.seed(t)
 el(57,95,29,9,(23,21,13,68));el(51,96,20,5,(10,9,8,88))
 for _ in range(48):tuft(rand(37,76),rand(89,101),'87873c')
 rock(40,94,11);rock(31,98,6);rock(65,95,7)
 if t=='bamboo':
  for a in range(9):
   x=rand(42,69);y=rand(86,99);k=rand(-21,21);v=rand(16,58)
   ln('30331c',x,y,x+k,v,w=6);ln('747b37',x,y,x+k,v,w=4);ln('afb055',x-1,y,x+k-1,v,w=1)
   for i in range(4):
    X=x+int(k*i/4);Y=y+int((v-y)*i/4)
    ln('333321',X-2,Y,X+2,Y-1);ln('aaad55',X-2,Y-1,X+1,Y-2)
   for j in range(3):
    X=x+k+rand(-13,13);Y=v+rand(-12,8)
    ln('4b5026',x+k,v+8,X,Y,w=2)
    for i in range(6):
     b=rand(-16,16);h=rand(6,16)
     pg(choice(['95a343','798836','59682c','adb24d']),X,Y,X+b//2-3,Y+h//3,X+b,Y+h,X+b//2+2,Y+h//3,o='404626')
 else:
  c='d88a32' if t=='tree' else '526936'
  for x,y in [(26,46),(49,30),(74,30),(63,46)]: leaves(x,y,18,13,tint(c,-28))
  for p,b in [([49,95,48,81,59,65,56,45,64,21],11),([48,87,40,63,24,48],6),([53,75,70,59,86,54],6),([57,52,50,43,37,35],6),([44,93,55,85,61,96],4)]:
   for w,C in [(b,'30251e'),(b-2,'644029'),(max(1,b-5),'885834')]:ln(C,*p,w=w)
   ln('a16b3e',*[a-2 if i%2==0 else a for i,a in enumerate(p)])
   ln('54331e',*p)
  for x,y,w in [(24,51,15),(35,41,19),(21,37,13),(56,34,17),(81,53,18),(78,41,15),(91,43,11),(65,20,20),(47,25,17),(52,13,12)]:
   leaves(x,y,w,int(w*(.68 if t=='tree' else .43)),tint(c,rand(-12,17)),95)
 grain(0,0,108,108,12);save(t)
for n in ('tree','pine','bamboo'):tree(n)
r.seed(247)
init(54,72)
el(27,58,21,6,(16,17,23,104));rock(23,53,16);rock(37,56,10);rock(10,56,5)
for _ in range(10):tuft(rand(8,46),rand(55,62))
grain(0,0,54,72,14);save('rock')
init(54,72);el(27,60,10,2,(14,25,29,106))
for x in range(17,38,2):
 i=rand(-8,8);y=rand(32,49)
 ln(choice(['788747','adad5e','506436']),x,60,x+i//2,y+6,x+i,y)
 if y<39:ln('ded3a5',x+i,y,x+i*1.4,y-6,w=2)
ln('5f9382',12,61,20,61);ln('4f8173',27,62,36,62)
for x,y,a in ((11,48,6),(38,54,7),(33,63,5)):
 el(x,y,a,a//2+1,'799342','304d2b');ln('9fa857',x-a+1,y,x,y-1);ln('294843',x,y,x+a,y+1)
el(38,52,4,2,'ffebbb');dot(38,50,'f3c86e');save('reeds')
init(54,72);brick(9,34,36,29,'928679');rec(11,37,32,21,'563b2b');ln('494638',10,61,44,61)
for j in range(3):
 for i in range(5):
  x=14+i*6;y=38+j*7
  for _ in range(5):
   b=x+rand(-5,5);h=y-rand(2,8)
   ln('39451f',x,y,b,h,w=4);ln(choice(['6e812d','97a740','54612a']),x,y,b,h,w=2)
  if (i+j)%2:el(x,y-7,1,2,'fff2cd');dot(x,y-8,'f5ae46')
save('crops')
init(288,180)
for _ in range(250):
 x=rand(8,279);y=rand(7,173)
 if 60<x<220 and 40<y<145 and r.random()>.22:continue
 el(x,y,rand(2,9),3,(43,30,19,105));rock(x,y,rand(2,7))
for _ in range(25):
 x=rand(15,260);y=rand(15,140);h=rand(-12,24)
 ln(K,x,y,x+17,y+h,w=7);ln('764f3a',x,y,x+17,y+h,w=4);ln('bf8354',x,y-2,x+17,y+h-2)
grain(0,0,288,180,16);save('rubble')

def bandit():
 sheet=Image.new('RGBA',(192,256))
 for i in range(4):
  for j in range(4):
   part(6,i,1 if j==3 else j)
   a=19-int(i in (1,2));b=24+int(j in (1,3))*2
   pg('332627',b-9,a,b-6,a-9,b+3,a-11,b+9,a-5,b+9,a+1,b+4,a,b,a+1,b-9,a+1,o=K)
   ln('492e28',b-3,a-6,b+1,a-9,b+3,a-7)
   pg('a3251f',b-9,a,b-10,a-4,b+3,a-6,b+9,a-4,b+9,a,b+5,a-1,b-3,a+1,o=K)
   ln('e16239',b-8,a-3,b+4,a-5,b+7,a-4)
   if j!=2:
    pg('3f3135',b-7,a+7,b,a+6,b+7,a+7,b+4,a+13,b-1,a+16,b-7,a+11,o=K)
    ln('5f494c',b-5,a+8,b-1,a+9,b+5,a+8)
   else:
    pg('3a2931',b-8,a,b+8,a,b+6,a+12,b-3,a+14,b-7,a+7,o=K)
    ln('6b4142',b-6,a+4,b-1,a+6,b+5,a+4)
   ln('b73220',b-9,a-1,b-12,a+6,b-17,a+4,w=2)
   if i!=3:
    pg('bbc4bf',9,38,13,40,8,50,3,54,6,49,o=K)
    ln('f7fff5',9,40,5,51);ln(K,7,38,15,42,w=3);ln('d59652',7,38,15,42)
   sheet.paste(im if j!=3 else im.transpose(Image.Transpose.FLIP_LEFT_RIGHT),(i*48,j*64))
 save('bandit',sheet)
bandit()
r.seed(808)
init(36,36)
for y in range(0,36,9):
 for x in range(-y%18-18,36,18):brick(x,y,18,9,tint('71685d',rand(-9,9)))
for x in (2,25):
 brick(x,0,10,36,'978b75')
 for y in (3,30):el(x+5,y,2,2,'6c5a46',K);dot(x+4,y-1,'f6cb85')
tuft(5,33);tuft(31,32);grain(0,0,36,36,9);save('levee')
init(36,36);el(18,28,17,5,(44,26,11,151))
rock(18,20,16);rock(27,26,7);rock(8,25,8);tuft(8,31)
ln('393332',20,5,15,13,19,16,16,23,w=2);ln('ffdb8f',21,5,16,13,20,16,17,21);ln('4f4843',15,13,11,14,7,10)
grain(0,0,36,36,12);save('crag')
init(180,108)
for x in [33,84,135]:
 for y in (74,85):brick(x-2,y,18,10,'6c6c66')
for x in (6,145):
 for i in range(4):
  wood(x+i*8,34+rand(-2,3),9,41,tint('85573e',rand(-10,8)))
 for y in (25,73):
  wood(x,y,31,7,'75513a')
  post(x,y-7)
for j in range(16):
 x=rand(26,124);y=rand(28,82)
 v=rand(-20,16);q=rand(6,28)
 ln(K,x,y,x+q,y+v,w=6);ln('70442b',x,y,x+q,y+v,w=4);ln('b88653',x,y-1,x+q,y+v-1)
 ln('699d95',x-6,y+5,x+4,y+5)
save('wreck')
init(36,90)
el(19,49,16,40,(7,23,21,140))
pg('5f412e',17,0,28,8,33,23,32,67,27,81,18,86,8,81,3,69,3,22,8,8,o=K)
pg('a8744c',17,3,28,13,29,65,26,78,18,81,9,78,6,65,7,14,o=K)
pg('3c2e27',17,6,26,16,26,68,23,76,12,76,8,67,8,19,o=K)
for y in (14,19,61,67,73):wood(9,y,17,6,'925f3c')
el(17,56,14,9,'ba8e5f',K);el(17,57,11,7,'39281c',K)
for y in range(54,27,-2):
 ln('af8051',3,y,8,y-5,15,y-8,21,y-8,27,y-5,31,y,w=4)
 for x in range(4,31):
  k=int(8*m.sqrt(max(0,1-((x-17)/14)**2)))
  dot(x,y-k,tint('cda16a',rand(-23,23)))
for y in (56,51,34,29):
 ln(K,3,y,8,y-5,15,y-8,21,y-8,27,y-5,31,y)
grain(0,0,36,90,10);save('boat')
# Western grain store breach. Kept separate to make normal and broken variants share floor position.
init(36,36)
for j in range(-12,37,14):
 for i in (0,18):brick(i,j,18,14,'96897b')
for j in (0,31):
 rec(1,j,13,5,'483a2b',K)
for x,y,s in [(4,6,5),(9,4,4),(13,5,3),(3,30,4),(11,31,4),(15,30,2),(21,9,3),(23,26,2)]:
 rock(x,y,s)
for j in range(15):
 x=rand(1,20);y=choice([rand(2,10),rand(24,34)]);ln('5d4534',x,y,x+rand(1,5),y-2,w=2);dot(x,y-1,'bd9a69')
for p in [(3,8,13,12),(10,25,19,30),(5,29,13,24)]:
 ln(K,*p,w=5);ln(W,*p,w=3)
grain(0,0,36,36,11);save('breach')

for n in ('sect','town'):
 init(24,24)
 el(12,19,10,3,(23,18,16,145))
 def gate(x,y,w,h,roof='4e6b71'):
  rec(x-w+2,y,w*2-3,h,'e7c78d',K)
  for j in (x-w+3,x+w-3):rec(j,y,2,h,'99412a',K)
  rec(x-2,y+h-4,5,4,'713923',K)
  pg(roof,x-w,y-3,x-w+3,y-2,x-2,y-5,x+2,y-5,x+w-3,y-2,x+w,y-3,x+w-1,y+1,x-w+1,y+1,o=K)
  ln('e6b76c',x-w+2,y,x+w-2,y)
 if n=='sect':
  gate(12,8,7,7,'873b21');gate(12,15,11,7,'a14e2a')
  el(12,2,1,2,'ffe2a1',K);dot(12,2,'ffdf87')
 else:
  gate(8,10,7,7);gate(17,12,6,6)
  rec(2,15,21,6,'a59e87',K)
  for x in range(2,22,4):rec(x,14,3,3,'d7ccb2',K)
  gate(12,15,8,7)
 save(n)

child=Image.new('RGBA',(192,256))
for j in range(4):
 for i in range(4):
  init(48,64)
  walk=[0,1,-1,0][i];lift=int(i in (1,2));profile=j in (1,3)
  el(24,59,8,2,(32,25,23,95))
  for sign in [-1,1]:
   x=24+sign*(2+int(i!=0));y=58+sign*walk
   rec(x-2,y-6,5,8,K);rec(x-1,y-6,3,5,'56645c');ln('946243',x-1,y,x+1,y)
  pg('bc6247',20,42,28,42,31,54,17,54,o=K)
  ln('e8ad65',19,52,29,52)
  if j!=2:ln('f4db99',21,43,24,47,27,43)
  ln(D,19,49,29,49,w=2)
  for sign in (-1,1):
   x=24+sign*6;y=50+walk*sign
   el(x,y,1,2,'ffe1ac',K);ln(K,24+sign*4,44,x,y-1,w=5)
   ln('db8352',24+sign*4,44,x,y-1,w=3)
  x=24+int(profile);y=36-lift
  for h in [x-6,x+6]:
   el(h,y-6,3,3,'37282a',K);ln('e86236',h-2,y-5,h+1,y-4)
  el(x,y,7,8,'392a2e',K)
  if j!=2:
   u=x+int(profile)*2
   el(u,y+2,6,5,'ffe0bd',K)
   pg('392a2e',x-6,y+4,x-6,y-4,x+4,y-5,x+6,y,x+3,y-2,x+1,y,x,y-1,x-2,y+1,x-3,y-1,o=K)
   for a in [u+2] if profile else [u-3,u+3]:
    rec(a-1,y+1,2,3,K);dot(a-1,y+1,'916044');ln('eea080',a-1,y+4,a,y+4)
   dot(u+int(profile)*2,y+5,'ad6a49')
  ln('624a47',x-5,y-3,x-3,y-5,x+2,y-5)
  child.paste(im if j!=3 else im.transpose(Image.Transpose.FLIP_LEFT_RIGHT),(i*48,j*64))
save('child',child)

init(54,72);el(27,58,18,5,(34,26,22,99))
brick(12,51,30,9,'736d61');brick(15,48,24,8,'969280')
pg('877e70',18,49,18,31,23,26,31,26,36,31,36,49,o=K)
ln('c4b9a4',19,47,19,31,24,27,30,27,35,31)
rec(23,30,9,17,'635c53','bdb09a')
for y in (33,38,42):
 ln('dfceaa',25,y,29,y);ln('dfceaa',27,y-1,27,y+2)
el(27,55,5,2,'5f4430',K)
for x in (25,27,29):ln('d29049',x,49,x,53);dot(x,48,'de4e2f')
for x in (12,16,36,42):tuft(x,58)
for x in (12,37,41):el(x,54,1,1,'fff3dd')
save('grave')
init(54,72);el(28,57,17,6,(40,31,30,125))
pg('afa595',13,56,15,45,20,39,27,38,34,48,40,51,38,59,23,60,o=K)
pg('d1c6ab',14,54,16,46,22,39,27,39,30,45,27,53,21,56)
ln('ad9171',17,46,24,49,27,57);ln('ece1c8',19,44,25,47,30,42)
ln('928269',29,50,35,50,37,57)
save('shroud')
init(36,36)
for i in range(17):rock(rand(4,31),rand(6,30),rand(2,5))
for i in range(4):tuft(rand(4,32),rand(8,31),'817b56')
save('debris')

