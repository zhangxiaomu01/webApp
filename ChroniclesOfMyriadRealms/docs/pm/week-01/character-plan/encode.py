"""Encode unmodified Godot viewport captures with Blender's sequencer."""
import bpy as B
from pathlib import Path
import struct
base=Path(__file__).resolve().parent
source=base.parents[3]/'.godot/testing/d55/game/.godot/testing/d54/capture'
frames=[source/f'{i:04}.png' for i in range(582)]
assert all(p.is_file() and p.stat().st_size for p in frames)
with frames[0].open('rb') as first:
 first.seek(16)
 w,h=struct.unpack('>II',first.read(8))
assert (w,h) in ((1296,756),(1440,840)),(w,h)
s=B.context.scene
s.render.engine='BLENDER_WORKBENCH'
s.frame_start,s.frame_end=1,len(frames)
r=s.render
r.resolution_x,r.resolution_y,r.resolution_percentage=w,h,100
r.fps=30;r.fps_base=1
r.use_sequencer=True
s.view_settings.view_transform="Standard"
s.view_settings.look="None"
v=s.sequence_editor_create()
strip=v.strips.new_image('Bailu',str(frames[0]),1,1)
for file in frames[1:]:strip.elements.append(file.name)
strip.frame_final_duration=len(frames)
r.image_settings.media_type='VIDEO'
r.ffmpeg.format='MPEG4'
r.ffmpeg.codec='H264'
r.ffmpeg.constant_rate_factor='PERC_LOSSLESS'
r.ffmpeg.ffmpeg_preset='GOOD'
r.ffmpeg.audio_codec='NONE'
r.use_file_extension=False
r.filepath=str(base/'Close.mp4')
B.ops.render.render(animation=True)
mov=v.strips.new_movie('Review',r.filepath,2,1)
print('Result',mov.frame_duration,mov.fps,mov.elements[0].orig_width,mov.elements[0].orig_height,Path(r.filepath).stat().st_size)
assert mov.frame_duration==len(frames) and abs(mov.fps-30)<.01

