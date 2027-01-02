"""Layout contact sheets from the Blender proofs. Uses Pillow and Microsoft YaHei."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import json,sys

here=Path(__file__).resolve().parent
tag=sys.argv[1]
work=here.parents[2]/'.godot/testing/d65art'/tag
out=work if tag.startswith('v') else here/tag
work.mkdir(parents=True,exist_ok=True)
spec=json.loads((out/'profiles.json').read_text(encoding='utf-8'))
def label(x,y,text,sz,color='#303233',bold=False,anchor='lm'):
    f=ImageFont.truetype('C:/Windows/Fonts/'+('msyhbd' if bold else 'msyh')+'.ttc',sz)
    draw.text((x,y),text,font=f,fill=color,anchor=anchor)
for path,title in [('', '正面  ·  俯 20°'),('angle','斜侧 55°  ·  俯 10°'),('side','侧面 89°  ·  平视')]:
    step=224
    sheet=Image.new('RGB',(step*8+16,2*(step+42)+90),'#f6f2e9')
    draw=ImageDraw.Draw(sheet)
    label(23,39,'白芦津  /  脸型校样',31,bold=True)
    label(sheet.width-20,39,f'清和眉眼    ·    H13    /    {title}',22,anchor='rm')
    for key,p in spec.items():
        i=int(key[1:])
        j='FM'.index(key[0])
        x=12+i*step
        y=80+j*(step+42)
        tile=Image.open(out/path/(key+'.png')).convert('RGB')
        sheet.paste(tile.resize((step-8,step-8),Image.Resampling.LANCZOS),(x,y))
        name=key+'   '+(p['key'].split()[-1] if i else '旧版')
        label(x+4,y+step+12,name,21,'#34615e' if i else '#886441',bold=True)
    label(7*step+27,382,'下颌与面颊对照',21,bold=True)
    label(7*step+27,448,'女修七款',19)
    label(7*step+27,485,'男修六款',19)
    label(7*step+27,522,tag.upper(),18,'#886441')
    sheet.save(work/((path or 'front')+'-grid.png'))
