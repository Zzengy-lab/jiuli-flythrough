from pathlib import Path
import numpy as np,bpy,hashlib,json,math
from mathutils import Quaternion
import os
out=Path(__file__).resolve().parent/'movie'
(out/'mesh').mkdir(exist_ok=True,parents=True)
os.chdir(out)
p=Path(bpy.data.filepath);s=bpy.context.scene
sig=hashlib.sha256(p.read_bytes()).hexdigest()
assert sig==json.loads((p.parent/'model-proof.json').read_text(encoding='utf8'))['sha256']
w=json.loads((p.parent/'world.json').read_text(encoding='utf8'));parts=w['parts']+json.loads((p.parent/'plus.json').read_text(encoding='utf8'))
assert len(parts)==len({n for n,k,l in parts})==len(bpy.data.meshes)==170
def save(n,a):Path(n+'.json').write_text(json.dumps(a,ensure_ascii=False),encoding='utf8')
for name,k,l in parts:
 m=bpy.data.meshes[name];nv=len(m.vertices)
 v=np.empty((nv,3),'f4');f=np.empty((l,3),'i4');a=np.empty((l,4),'f4');mat=np.empty(l,'i4')
 assert len(m.polygons)==l and len(m.loops)==l*3
 m.vertices.foreach_get('co',v.ravel());m.loops.foreach_get('vertex_index',f.ravel())
 m.attributes['Albedo'].data.foreach_get('color',a.ravel());m.polygons.foreach_get('material_index',mat)
 c=np.rint(a**(1/2.2)*255).astype('u1');c[:,3]=mat
 if not 21<=k<40:
  o=s.objects[name];assert not o.hide_render and np.allclose(o.matrix_world,np.eye(4))
 np.savez('mesh/%d.npz'%k,v=v,f=f,c=c)
trees=[];ids={n:k-21 for n,k,l in parts[21:40]}
for o in sorted(s.objects,key=lambda o:o.name):
 if o.name.startswith('JL-') and not o.hide_render:trees.append([o.location.x*1.08+1118,923-o.location.y*1.08,o.scale.z*10,ids[o.data.name],o.rotation_euler.z])
assert len(trees)==13623
save('world',dict(parts=parts[:40],trees=trees));save('plus',parts[40:]);save('clear',[])
c=s.camera
def curves(o,k):
 a=[f for l in o.animation_data.action.layers for st in l.strips for bag in st.channelbags for f in bag.fcurves if f.data_path==k]
 assert all(len(f.keyframe_points)==3571 for f in a)
 return sorted(a,key=lambda f:f.array_index)
lc=curves(c,'location');rot=curves(c,'rotation_quaternion');lens=curves(c.data,'lens')[0]
cam=[]
for i in range(1,3572):
 R=Quaternion(tuple(f.evaluate(i) for f in rot)).normalized().to_matrix().transposed()
 cam.append([[f.evaluate(i) for f in lc],*[list(r) for r in R],math.degrees(2*math.atan(c.data.sensor_width*.5/lens.evaluate(i)))])
save('camera',cam)
save('version',dict(file=p.name,blendSHA256=sig,blender=bpy.app.version_string,camera=c.name,frames=len(cam),parts=len(parts),trees=len(trees),resolution=[2560,1440],fps=60))
print('BLEND EXPORT OK',sig,len(cam),sum(r[2] for r in parts))
