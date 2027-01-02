"""Cropped preview of the first 5 seconds of gameplay, no interpolation."""
from pathlib import Path
from PIL import Image
folder=Path(__file__).resolve().parent
route=folder.parents[3]/'.godot/testing/d57/run'
def read(i):
 with Image.open(route/f'{i:04d}.png') as frame:
  assert frame.size==(1440,840)
  return frame.crop((550,266,910,512)).convert('RGB')
samples=Image.new('RGB',(360,246*5))
for row,i in enumerate([0,37,75,92,126]):
 samples.paste(read(i),(0,row*246))
# Keep the small red sash and jade pieces visible in the shared GIF palette.
sampler=Image.new('RGB',(360,246*6))
sampler.paste(samples)
sampler.paste(read(0).crop((112,40,232,204)).resize((180,246)),(0,246*5))
sampler.paste(read(99).crop((140,40,260,204)).resize((180,246)),(180,246*5))
palette=sampler.quantize(colors=256)
frames=[read(i).quantize(palette=palette,dither=Image.Dither.NONE) for i in range(150)]
output=folder/'Bridge.gif'
frames[0].save(output,save_all=True,append_images=frames[1:],duration=[30,40,30]*50,loop=0,optimize=False,disposal=1)
with Image.open(output) as gif:
 print('Preview',gif.size,gif.n_frames,output.stat().st_size)
 total=0
 for i in range(gif.n_frames):
  gif.seek(i);total+=gif.info["duration"]
 assert total==5000,total
