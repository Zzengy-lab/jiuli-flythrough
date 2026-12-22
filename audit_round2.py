"""Read the saved blend; compare actual objects with the build manifest. Fail on any duplicate."""
import bpy,numpy as np,json,sys,os,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from audit_parts import validate
s=bpy.context.scene
w=json.load(open('world.json',encoding='utf8'))
parts=w['parts']+json.load(open('plus.json',encoding='utf8'))
part_names=[p[0] for p in parts]
assert len(part_names) == len(set(part_names))
validate(parts)
meshes=[o for o in s.objects if o.type=='MESH']
static=[o for o in meshes if not o.name.startswith('JL-')]
assert sorted(o.name for o in static)==sorted(n for n,k,_ in parts if not 21<=k<40)
assert sorted(m.name for m in bpy.data.meshes)==sorted(part_names)
assert len(bpy.data.meshes)==len(parts)
dorms=[o for o in meshes if '眷诚斋' in o.name]
assert len(dorms)==len(set(o.data.as_pointer() for o in dorms))==16
assert not any(o.hide_render for o in static)
for n,k,count in parts:
 m=bpy.data.meshes[n]
 if not 72<=k<=111:
  with np.load(f'mesh/{k}.npz') as a:
   v=np.empty((len(m.vertices),3),'f4');m.vertices.foreach_get('co',v.ravel())
   f=np.empty(len(m.loops),'i4');m.loops.foreach_get('vertex_index',f)
   assert np.array_equal(v,a['v']) and np.array_equal(f,a['f'].ravel()),n
   assert count==len(m.polygons),n
 if k==67:
  co=v.copy()
  # Compare the truss vertices with the pre-fix baseline in its own 7.2 degree axes.
  truss=v[v[:,2]>11.4]
  an=np.radians(7.2);unit=np.array([[np.cos(an),np.sin(an)],[-np.sin(an),np.cos(an)]])
  xy=truss[:,:2]@unit
  xy-=.5*(xy.min(0)+xy.max(0))
  nodes=np.array([[x,y] for x in range(-15,16,3) for y in range(-15,16,3)])
  assert all(np.linalg.norm(xy-p,axis=1).min()<.09 for p in nodes)
  assert abs(co[:,2].max()-11.625)<.002
  assert np.allclose(np.ptp(xy,axis=0),30,atol=.16)
 if k==18:
  # The 12-triangle body starts at .04 and is wider than a service pier.
  pts=v.reshape((-1,8,3));span=np.linalg.norm(pts[:,1]-pts[:,0],axis=1)
  body=pts[(np.abs(pts[:,0,2]-.04)<.0001)&(span>20)]
  num=np.rint((body[:,4,2]-.04)/3.08).astype(int)
  assert list(num)==[r[2] for r in w['urban']['lots_xy_floors_distance_m']]
  assert set(num)<=set(range(5,9))|set(range(12,17))
 if k==169:
  assert len(v)>0 and v[:,2].min()>0
trees=[o for o in meshes if o.name.startswith('JL-')]
cuts=set(json.load(open('clear.json')))
assert {int(o.name[3:]) for o in trees}==set(range(len(w['trees'])))-cuts
for o in trees:
 x,y,h,kind,ang=w['trees'][int(o.name[3:])]
 assert abs(o.location.x*1.08+1118-x)<.001 and abs(923-o.location.y*1.08-y)<.001 and abs(o.scale.z*10-h)<.001
assert s.render.engine=='CYCLES' and s.frame_end==3571 and s.camera.name=='FPV • 60p'
import collections
result=dict(sha256=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),part_count=len(parts),unique_names=len(set(part_names)),unique_mesh_datablocks=len(bpy.data.meshes),static_objects=len(static),tree_instances=len(trees),dormitory_mesh_components=len(dorms),dormitories=len(dorms),dormitory_names=sorted(o.name for o in dorms),city=parts[18],hardscape=parts[169],storeys=collections.Counter(map(int,num)),tall_min_distance_m=min(r[3] for r in w['urban']['lots_xy_floors_distance_m'] if r[2]>=12),grid_axes_m=[30,30],upper_nodes=len(nodes),grid_z_max=float(co[:,2].max()),assembly_aabb_m=np.ptp(co,axis=0).tolist(),grid_vertices=len(co),grid_faces=parts[67][2])
Path('model-proof.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
print('OK',len(dorms),len(num),len(trees),result['sha256'])
