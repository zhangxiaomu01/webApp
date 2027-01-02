"""Estimate a lower bound for trimmed D54 sprites, retaining a two-pixel border."""
from pathlib import Path
from PIL import Image
root=Path(__file__).resolve().parents[4]/'assets/BailuMotion'
counts=dict(idle=1,walk=26,cut=36,rise=35,thrust=30,sweep=38)
base=0
for name,n in counts.items():
 total=0
 for d in range(8):
  with Image.open(root/f'{d}-{name}.png') as page:
   for i in range(n):
    x=192*(i%8); y=192*(i//8)
    x0,y0,x1,y1=page.crop((x,y,x+192,y+192)).getchannel('A').getbbox()
    total+=(x1-x0+4)*(y1-y0+4)
 base+=total
 print(name,n*8,round(total*4*4/3/1048576,2),'MiB')
print('Theoretical total (RGBA8 plus mips):',round(base*4*4/3/1048576,2),'MiB')
