import bpy,json,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from pathlib import Path
s=bpy.context.scene
c=s.camera
assert not c.parent and not c.constraints
curves=[fc for L in c.animation_data.action.layers for st in L.strips for bag in st.channelbags for fc in bag.fcurves if fc.data_path=='location']
curves.sort(key=lambda f:f.array_index)
assert len(curves)==3 and all(len(f.keyframe_points)==3571 and all(key.interpolation=='LINEAR' for key in f.keyframe_points) for f in curves)
pts=[Vector(tuple(f.evaluate(i) for f in curves)) for i in range(1,3572)]
err=max((p-Vector(f[0])).length for p,f in zip(pts,json.load(open('camera.json'))))
assert err<.001
cuts={900,1248,1452,1916,2787}
valid=[i for i in range(len(pts)-1) if i+1 not in cuts]
maxstep=max((pts[i+1]-pts[i]).length for i in valid)
kd=KDTree(len(pts))
for i,p in enumerate(pts):kd.insert(p,i)
kd.balance()
deps=bpy.context.evaluated_depsgraph_get()
memo={};hit=[];near=[(100000,None,None)]*2;trunk=[];tested=0
P=np.array(pts)
tall=[o for o in s.objects if o.name.startswith('JL-') and o.scale.z>.30]
xyz=np.array([o.location for o in tall])
for o in s.objects:
 if o.type!='MESH':continue
 tree=o.name.startswith('JL-')
 A=o.matrix_world.inverted()
 corners=np.array([o.matrix_world@Vector(t) for t in o.bound_box])
 lo=corners.min(0);hi=corners.max(0)
 if tree:
  ctr=Vector((lo+hi)*.5)
  possible=[i for _,i,_ in kd.find_range(ctr,float(np.linalg.norm(hi-lo)*.5)+maxstep+3)]
  if not possible:continue
  if o.data.name not in memo:memo[o.data.name]=BVHTree.FromObject(o,deps)
  b=memo[o.data.name]
 else:
  b=BVHTree.FromObject(o,deps)
  possible=np.where(np.all((P>=lo-maxstep-5)&(P<=hi+maxstep+5),axis=1))[0]
  if o.name.startswith(('01 ·','02 ·','03 ·','04 ·','05 ·','06 ·','07 ·','14 · 成都远景 / 城市轮廓','35 ·','36 ·','45 ·','48 ·','53 ·','54 · 交大路')):
   for j in np.where(np.all((xyz[:,:2]>=lo[:2])&(xyz[:,:2]<=hi[:2]),axis=1))[0]:
    tr=tall[j];h=tr.scale.z*10
    z0=tr.location+Vector((0,0,.55))
    if b.ray_cast(A@z0,Vector((0,0,1)),h*.78-.55)[0] is not None:trunk.append((tr.name,o.name))
 for i in possible:
  i=int(i);p=A@pts[i]
  d=b.find_nearest(p)[3]*o.scale.z
  if d<near[int(tree)][0]:near[int(tree)]=(d,i+1,o.name)
  if i+1 in cuts or i+1==len(pts):continue
  q=A@pts[i+1];v=q-p
  if v.length>1.e-6:
   tested+=1
   if b.ray_cast(p,v.normalized(),v.length)[0] is not None:hit.append((o.name,i+1))
res=dict(frames=len(pts),continuous_pairs=len(valid),cut_after=sorted(cuts),clip_start_m=c.data.clip_start,nearest_static=near[0],nearest_vegetation=near[1],pose_error_m=err,segment_tests=tested,clips=hit,tall_trunks=len(tall),trunk_axis_contacts=trunk)
print(str(res)[:900])
Path('space.json').write_text(json.dumps(res,ensure_ascii=False,indent=2),encoding='utf8')
assert not hit and min(d[0] for d in near)>c.data.clip_start and not trunk
