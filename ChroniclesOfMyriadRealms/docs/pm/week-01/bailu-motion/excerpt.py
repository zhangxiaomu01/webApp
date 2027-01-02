from pathlib import Path
from PIL import Image
base=Path(__file__).resolve().parent
source=base.parents[3]/'.godot/testing/d54/capture'
def read(i):
 with Image.open(source/f'{i:04}.png') as im:
  return im.crop((378,222,1062,564)).convert('RGB')
palette=read(47).quantize(256)
frames=[read(i).quantize(palette=palette,dither=Image.Dither.NONE) for i in range(147)]
frames[0].save(base/'Bridge.gif',save_all=True,append_images=frames[1:],duration=[30,40,30]*49,loop=0,optimize=False,disposal=1)
