"""Pack the transparent Blender frames at one atlas pixel per world unit."""
from pathlib import Path
from PIL import Image
import sys
D=Path(__file__).resolve().parents[4]
cache=D/'.godot/testing/d54'
out=D/'assets/BailuMotion'
out.mkdir(exist_ok=True,parents=True)
counts=dict(idle=1,walk=26,cut=36,thrust=30,rise=35,sweep=38)
for clip,n in counts.items():
 if sys.argv[1:] and clip not in sys.argv[1:]:continue
 limits=[]
 for d in range(8):
  sheet=Image.new('RGBA',(192*8,192*((n+7)//8)))
  for i in range(n):
   name=cache/f'{d}-{clip}-{i:02}.png'
   assert name.stat().st_mtime>=Path(__file__).with_name('render.py').stat().st_mtime,name
   with Image.open(name) as im:
    assert im.size==(384,384) and im.mode=='RGBA'
    x,y,r,b=im.getbbox()
    assert min(x,y,384-r,384-b)>1,(name,x,y,r,b)
    limits.append((b-y)/2)
    sheet.paste(im.resize((192,192),Image.Resampling.LANCZOS),(i%8*192,i//8*192))
  sheet.save(out/f'{d}-{clip}.png')
 print(clip,len(limits),min(limits),max(limits),flush=True)

