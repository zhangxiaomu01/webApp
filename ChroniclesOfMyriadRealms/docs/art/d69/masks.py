"""D69 · GLB vertex pigment labels for the untouched D67 assembly."""
import sys,hashlib,base64,json
from pathlib import Path
import numpy as np
import bpy
from collections import Counter

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[2]
GLB=ROOT/'assets/HumanCrowd/Human.glb'
MASTER=ROOT/'assets/HumanWardrobe/Human-D67.blend'
DEF=json.loads((GLB.parent/'receipt.json').read_text('utf8'))
def sha(data):return hashlib.sha256(data).hexdigest().upper()

def build():
 assert bpy.app.background
 buf=GLB.read_bytes()
 assert sha(buf)==DEF['glb'] and sha(MASTER.read_bytes())==DEF['blend']
 l=int.from_bytes(buf[12:16],'little')
 doc=json.loads(buf[20:20+l])
 def read(ac):
  a=doc['accessors'][ac];v=doc['bufferViews'][a['bufferView']]
  assert not v.get('byteStride')
  start=28+l+v.get('byteOffset',0)+a.get('byteOffset',0)
  return np.frombuffer(buf,dtype={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']],offset=start,
   count=a['count']*{'VEC4':4,'VEC3':3,'SCALAR':1}[a['type']]).reshape(a['count'],-1)
 bpy.ops.wm.open_mainfile(filepath=str(MASTER),load_ui=False,use_scripts=False)
 masks={}
 access=set()
 audit={}
 for node in doc['nodes']:
  if 'mesh' not in node:continue
  key=node['name']
  source=DEF['hair'][key]['source'] if key in DEF['hair'] else 'Face'+key[0] if key in DEF['faces'] else 'Body' if key=='BodyFerry' else key
  m=bpy.data.objects[source].data
  m.calc_loop_triangles()
  prim=doc['meshes'][node['mesh']]['primitives'][0]
  ac=prim['attributes']['COLOR_0']
  assert ac not in access
  access.add(ac)
  color=read(ac)
  assert color.dtype=='<u2' and (color[:,3]==65535).all()
  indices=read(prim['indices']).ravel()
  tri=m.loop_triangles
  assert len(indices)==len(tri)*3
  attr=m.attributes.get('D59Pigment')
  tags=np.zeros(len(indices),dtype=np.int32)
  if attr:
   vals=np.empty(len(attr.data),dtype=np.int32)
   attr.data.foreach_get('value',vals)
   tags=np.empty(len(indices),dtype=np.int32)
   tri.foreach_get('vertices' if attr.domain=='POINT' else 'loops',tags)
   tags=vals[tags]
  # Ordering proof: all indexed corner RGBA values must match the original
  # palette independently of source vertex splits on normals or shading.
  pal=m.color_attributes['Palette']
  colors=np.empty(len(pal.data)*4,dtype=np.float32)
  pal.data.foreach_get('color',colors)
  lut=np.empty(len(indices),dtype=np.int32)
  tri.foreach_get('vertices' if pal.domain=='POINT' else 'loops',lut)
  predicted=colors.reshape(-1,4)[lut]
  d=np.abs(predicted-color[indices]/65535.)
  assert d.max()<.00004,(key,d.max())
  labels=np.full(len(color),255,dtype=np.uint8)
  labels[indices]=tags
  assert np.array_equal(labels[indices],tags) and labels.max()<=4
  assert np.all(np.ptp(tags.reshape(-1,3),axis=1)==0)
  masks[key]=base64.b64encode(labels.tobytes()).decode('ascii')
  audit[key]=dict(n=len(color),source=source,counts=[int((labels==i).sum()) for i in range(5)])
 assert len(access)==89
 (OUT/'masks.json').write_text(json.dumps({'sha256':sha(buf),'masks':masks},separators=(',',':')),'utf8')
 (OUT/'audit.json').write_text(json.dumps({'master':sha(MASTER.read_bytes()),'glb':sha(buf),'meshes':audit},indent=1,ensure_ascii=False),'utf8')
 for key,n in audit.items():
  if key not in DEF['faces'] or key in ('F01L1','M01L1'):print(key,n['counts'])
 assert sha(GLB.read_bytes())==DEF['glb'] and sha(MASTER.read_bytes())==DEF['blend']
if __name__=='__main__':build()

