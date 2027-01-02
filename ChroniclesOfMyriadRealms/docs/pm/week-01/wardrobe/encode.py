"""Encode the town viewport or the native Blender motion study. Frame numbers are zero-based."""
from pathlib import Path
import bpy as B
import struct, sys, hashlib, json

assert B.app.background
here=Path(__file__).resolve().parent
test=here.parents[3]/'.godot/testing/d59pm/capture'
turn='--turn' in sys.argv
studio='--studio' in sys.argv
job='studio' if studio else 'turn' if turn else 'reel'
if studio:
    assert not turn
    frames=test.parent/'strikes'
    series=json.loads((frames/'manifest.json').read_text(encoding='utf8'))
    count=720
    size=(960,600)
    assert len(series['frames'])==count
    info=dict(blend=series['sha256'],version=series['blender'],size=size)
    walks=[]
    for j,hair in enumerate((15,17,19)):
        entry=series['frames'][f'{j*240:04}']
        assert entry['controls']['Hair']==hair
        walks.append(dict(settings=entry['controls'],start=j*240,halfSpeed=j*240+80,
                     wide=entry['view'],close=series['frames'][f'{j*240+80:04}']['view']))
else:
    info=json.loads((test/'assets/HumanRealtime/appearance.json').read_text())
    size=(672,480)
    frames=test/'.godot/testing/d57'/job
    log=(test/(job+'.log')).read_text(encoding='utf-8')
    count=2160 if turn else 3360
    assert 'ERROR' not in log and (('Turn' if turn else 'Reel')+f' complete {count}') in log
    walks=[line for line in log.splitlines() if line.startswith('Turn P' if turn else 'Review W')]
    assert len(walks)==(9 if turn else 20)
    for i,line in enumerate(walks):
        if turn:
            assert line.startswith(f'Turn P{i+1:02} frames=240 moved=208 offset=')
            assert float(line.split('offset=')[1])<.01
        else:
            assert line.startswith(f'Review W{i%10+1} sex={i//10} strike={(i%10+2*(i//10))%4+1} ')
for i in range(count):
    path=frames/f'{i:04}.png'
    with path.open('rb') as f:
        f.seek(16)
        assert struct.unpack('>II',f.read(8))==size
    assert path.stat().st_size>(12000 if studio else 32000), path
s=B.context.scene
s.render.engine='BLENDER_WORKBENCH'
s.frame_start,s.frame_end=1,count
r=s.render
r.resolution_x,r.resolution_y,r.resolution_percentage=(*size,100)
r.fps=30
r.fps_base=1
r.use_sequencer=True
s.view_settings.view_transform="Standard"
s.view_settings.look="None"
v=s.sequence_editor_create()
strip=v.strips.new_image('Bailu',str(frames/'0000.png'),1,1)
for i in range(1,count):
    strip.elements.append(f'{i:04}.png')
strip.frame_final_duration=count
r.image_settings.media_type='VIDEO'
r.ffmpeg.format='MPEG4'
r.ffmpeg.codec='H264'
r.ffmpeg.constant_rate_factor='PERC_LOSSLESS'
r.ffmpeg.ffmpeg_preset='GOOD'
r.ffmpeg.audio_codec='NONE'
r.use_file_extension=False
r.filepath=str(here/('Studio.mp4' if studio else 'Turn.mp4' if turn else 'Wardrobe.mp4'))
B.ops.render.render(animation=True)
mov=v.strips.new_movie('Review',r.filepath,2,1)
assert mov.frame_duration==count and abs(mov.fps-30)<.01
info.update(frames=mov.frame_duration,fps=mov.fps,sha256=hashlib.sha256(Path(r.filepath).read_bytes()).hexdigest(),chapters=walks)
(here/(job+'.json')).write_text(json.dumps(info,indent=2),encoding='utf8')
print(mov.frame_duration,mov.fps,info['sha256'])
