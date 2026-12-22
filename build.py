import bpy,sys,json,math,numpy as np,os
from mathutils import Matrix,Vector
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.name='九里 · 晴昼 | JIULI 58'
s.render.engine='CYCLES';s.cycles.samples=48;s.cycles.max_bounces=5;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=3;s.cycles.use_denoising=True;s.cycles.device='CPU'
s.render.resolution_x=2560;s.render.resolution_y=1440;s.render.resolution_percentage=100
s.render.fps=60;s.frame_start=1;s.frame_end=3571;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.compression=16
s.render.filepath='//frames/';s.render.use_persistent_data=True;s.render.use_motion_blur=True;s.render.motion_blur_shutter=.34
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
s.view_settings.exposure=-.64
C={}
def obj(n,data,col):
 if col not in C:
  C[col]=bpy.data.collections.new(col);s.collection.children.link(C[col])
 o=bpy.data.objects.new(n,data);C[col].objects.link(o);return o
def node(t,k,x,y):
 a=t.nodes.new(k);a.location=(x,y);return a
s.world=bpy.data.worlds.new('成都 · 晴空');s.world.use_nodes=True
t=s.world.node_tree;bg=t.nodes.get('Background');bg.inputs[1].default_value=.245
sky=node(t,'ShaderNodeTexSky',-380,200)
if hasattr(sky,'sun_disc'):sky.sun_disc=False
sky.sun_elevation=.78;sky.sun_rotation=2.32
if hasattr(sky,'altitude'):sky.altitude=490
t.links.new(sky.outputs[0],bg.inputs[0])
sun=bpy.data.lights.new('西南日照','SUN');sun.energy=6.9;sun.color=(1,.88,.73);sun.angle=.029
L=obj('日光',sun,'00 | 摄影');L.rotation_euler=Vector((.45,.72,-.79)).to_track_quat('-Z','Y').to_euler()
# A physical sky illuminates the model. Add procedural cloud cover only for camera and mirror rays
def attach(t,a,b):t.links.new(a,b)
def chan(t,x,y,val):
 n=node(t,'ShaderNodeValToRGB',x,y);c=n.color_ramp
 for e,(p,v) in zip(c.elements,val):
  e.position=p;e.color=(*v,1.)
 return n
def scalevec(t,g,x,y,scale):
 m=node(t,'ShaderNodeVectorMath',x,y);m.operation='MULTIPLY';m.inputs[1].default_value=scale;attach(t,g,m.inputs[0]);return m.outputs[0]
def texture(t,g,x,y,freq,detail):
 no=node(t,'ShaderNodeTexNoise',x,y);no.inputs['Scale'].default_value=freq;no.inputs['Detail'].default_value=detail;attach(t,g,no.inputs[0]);return no.outputs[0]
def tint(t,a,b,x,y,f=1):
 mm=node(t,'ShaderNodeMixRGB',x,y);mm.blend_type='MULTIPLY';mm.inputs[0].default_value=f;attach(t,a,mm.inputs[1]);attach(t,b,mm.inputs[2]);return mm.outputs[0]
geo=node(t,'ShaderNodeTexCoord',-1320,-100);norm=geo.outputs['Generated']
xyz=node(t,'ShaderNodeSeparateXYZ',-1100,-120);attach(t,norm,xyz.inputs[0])
ng=node(t,'ShaderNodeMath',-908,-85);ng.operation='MULTIPLY';ng.inputs[1].default_value=1.;attach(t,xyz.outputs[2],ng.inputs[0])
gr=chan(t,-630,-160,[(.018,(.95,1.225,1.46)),(.59,(.128,.462,.96))]);attach(t,ng.outputs[0],gr.inputs[0])
nu=texture(t,scalevec(t,norm,-1180,-470,(1,1,2.35)),-960,-465,4.1,6.5)
cloud=chan(t,-630,-430,[(.517,(0,0,0)),(.694,(.96,.96,.96))]);attach(t,nu,cloud.inputs[0])
mx=node(t,'ShaderNodeMixRGB',-260,-140);attach(t,cloud.outputs[0],mx.inputs[0]);attach(t,gr.outputs[0],mx.inputs[1]);mx.inputs[2].default_value=(1.86,1.91,2,1)
photo=node(t,'ShaderNodeBackground',0,-290);attach(t,mx.outputs[0],photo.inputs[0]);photo.inputs[1].default_value=1.38
lp=node(t,'ShaderNodeLightPath',-270,495);ma=node(t,'ShaderNodeMath',0,452);ma.operation='MAXIMUM';attach(t,lp.outputs[0],ma.inputs[0]);attach(t,lp.outputs['Is Glossy Ray'],ma.inputs[1])
combo=node(t,'ShaderNodeMixShader',302,100);attach(t,ma.outputs[0],combo.inputs[0]);attach(t,bg.outputs[0],combo.inputs[1]);attach(t,photo.outputs[0],combo.inputs[2]);out=t.nodes.get('World Output');out.location.x=560;attach(t,combo.outputs[0],out.inputs[0])

mats=[]
for i,n in enumerate(['砂岩与面砖','幕墙','枝叶','草皮','镜湖','金属','沥青','步道与地砖']):
 m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree
 sh=t.nodes.get('Principled BSDF');sh.inputs['Roughness'].default_value=[.66,.236,.62,.84,.148,.29,.8,.72][i];sh.inputs['Metallic'].default_value=[0,.41,0,0,.1,.65,0,0][i]
 at=node(t,'ShaderNodeAttribute',-590,210);at.attribute_name='Albedo'
 t.links.new(at.outputs['Color'],sh.inputs['Base Color'])
 if i in (0,2,3,4,6):
  g=node(t,'ShaderNodeNewGeometry',-1100,-120)
  no=node(t,'ShaderNodeTexNoise',-880,-120);no.inputs['Scale'].default_value={0:8,2:6,3:1,4:1.8,6:24}[i];no.inputs['Detail'].default_value=4.5
  t.links.new(g.outputs['Position'],no.inputs['Vector'])
  bu=node(t,'ShaderNodeBump',-360,-60);bu.inputs['Distance'].default_value=[.02,0,.12,.16,.065,0,.035][i];bu.inputs['Strength'].default_value=.45
  t.links.new(no.outputs[0],bu.inputs['Height']);t.links.new(bu.outputs[0],sh.inputs['Normal'])
 if i==4:
  sh.inputs['IOR'].default_value=1.333;sh.inputs['Coat Weight'].default_value=.46
  no.noise_dimensions='4D';no.inputs['W'].default_value=0;no.inputs['W'].keyframe_insert('default_value',frame=1);no.inputs['W'].default_value=6;no.inputs['W'].keyframe_insert('default_value',frame=3571)
 if i==2:
  tr=node(t,'ShaderNodeBsdfTranslucent',0,-320);t.links.new(at.outputs[0],tr.inputs[0]);mix=node(t,'ShaderNodeMixShader',340,90);mix.inputs[0].default_value=.25
  t.links.new(sh.outputs[0],mix.inputs[1]);t.links.new(tr.outputs[0],mix.inputs[2]);out=t.nodes.get('Material Output');out.location.x=560;t.links.new(mix.outputs[0],out.inputs[0])

 g2=node(t,'ShaderNodeNewGeometry',-1850,-620).outputs['Position']
 base=at.outputs['Color']
 if i in (0,3,6,7):
  vec=scalevec(t,g2,-1660,-760,{0:(2.3,2.3,.186),3:(.18,.18,.25),6:(.128,.128,.17),7:(1.,1.,1.)}[i])
  freq=texture(t,vec,-1450,-760,1.6,5.9)
  col1=chan(t,-1190,-694,[(.26,(.646,.60,.542) if i==0 else (.32,.335,.297)),(.637,(1.054,1.03,1.0))]);attach(t,freq,col1.inputs[0])
  base=tint(t,base,col1.outputs[0],-508,-688,.43 if i==0 else (.88 if i==3 else .36))
  if i in (0,7):
   # triplanar projected mortar joint
   dot=node(t,'ShaderNodeSeparateXYZ',-1650,-1150);attach(t,g2,dot.inputs[0])
   xy=node(t,'ShaderNodeMath',-1440,-1100);xy.operation='ADD';attach(t,dot.outputs[0],xy.inputs[0]);attach(t,dot.outputs[1],xy.inputs[1])
   uv=node(t,'ShaderNodeCombineXYZ',-1220,-1170)
   if i==0:attach(t,xy.outputs[0],uv.inputs[0]);attach(t,dot.outputs[2],uv.inputs[1])
   else:attach(t,dot.outputs[0],uv.inputs[0]);attach(t,dot.outputs[1],uv.inputs[1])
   brick=node(t,'ShaderNodeTexBrick',-970,-1100)
   attach(t,uv.outputs[0],brick.inputs[0]);brick.offset=0 if i==0 else .5;brick.offset_frequency=2
   for j,v0 in [(1,.91),(2,1.04),(3,.445)]:brick.inputs[j].default_value=(v0,v0,v0,1)
   for key,number in [('Scale',1.),('Mortar Size',.003 if i==0 else .008),('Mortar Smooth',.38),('Brick Width',.236 if i==0 else .86),('Row Height',.078 if i==0 else .432)]:brick.inputs[key].default_value=number
   base=tint(t,base,brick.outputs[0],-394,-985,.45 if i==0 else .66)
   if i==7:
    bb=node(t,'ShaderNodeBump',-255,-580);bb.inputs['Strength'].default_value=.35;bb.inputs['Distance'].default_value=.015;attach(t,brick.outputs[0],bb.inputs['Height']);attach(t,bb.outputs[0],sh.inputs['Normal'])
  if i==3:
   nc=texture(t,g2,-1390,-1545,9.6,4);cc=chan(t,-1120,-1520,[(.292,(.355,.42,.205)),(.689,(1.37,1.38,1.02))]);attach(t,nc,cc.inputs[0]);base=tint(t,base,cc.outputs[0],-237,-1303,.72)
  attach(t,base,sh.inputs['Base Color'])
 if i==2:
  bu.inputs['Strength'].default_value=.15;bu.inputs['Distance'].default_value=.025
  mix.inputs[0].default_value=.37
 if i==4:
  bu.inputs['Strength'].default_value=.48;bu.inputs['Distance'].default_value=.038
  attach(t,scalevec(t,g2,-1140,-360,(.67,2.78,.7)),no.inputs[0])
  sh.inputs['Coat Weight'].default_value=.67;sh.inputs['Coat Roughness'].default_value=.083
 if i==1:
  ng=texture(t,scalevec(t,g2,-1540,-620,(2,2,.3)),-1250,-560,1.29,4.5)
  rc=chan(t,-980,-560,[(.18,(.087,)*3),(.73,(.286,)*3)]);attach(t,ng,rc.inputs[0]);attach(t,rc.outputs[0],sh.inputs['Roughness'])
  sh.inputs['Coat Weight'].default_value=.32
 if i==6:
  bu.inputs['Strength'].default_value=.34;bu.inputs['Distance'].default_value=.017

 mats.append(m)
w=json.load(open('world.json',encoding='utf8'));protos=[];w['parts']+=json.load(open('plus.json',encoding='utf8'))
import bmesh
sys.path.insert(0,os.getcwd())
from audit_parts import validate
validate(w['parts'])

def metal(title,bronze=False):
 mat0=mats[5].copy();mat0.name=title;t=mat0.node_tree;bs=t.nodes.get('Principled BSDF')
 bs.inputs['Metallic'].default_value=.80 if bronze else .79
 geo=node(t,'ShaderNodeNewGeometry',-1550,-280).outputs['Position']
 vec=scalevec(t,geo,-1340,-290,(1.,1.,1.) if bronze else (3.5,3.5,.68))
 worn=texture(t,vec,-1040,-350,2.93,4.2)
 rough=chan(t,-740,-420,[(.26,(.294 if bronze else .319,)*3),(.72,(.363 if bronze else .387,)*3)])
 attach(t,worn,rough.inputs[0]);attach(t,rough.outputs[0],bs.inputs['Roughness'])
 shade=chan(t,-844,-721,[(.24,(.67,.615,.581)),(.71,(.988,.956,.877))]);attach(t,worn,shade.inputs[0])
 attr=next(a for a in t.nodes if a.type=='ATTRIBUTE')
 attach(t,tint(t,attr.outputs['Color'],shade.outputs[0],-320,-699,.47),bs.inputs['Base Color'])
 scratch=texture(t,scalevec(t,geo,-1250,-971,(2,2,.32) if not bronze else (1,1,1)),-961,-1001,62,3.)
 bump=node(t,'ShaderNodeBump',-337,-932);bump.inputs['Strength'].default_value=.16;bump.inputs['Distance'].default_value=.005
 attach(t,scratch,bump.inputs['Height']);attach(t,bump.outputs[0],bs.inputs['Normal'])
 return mat0
bronze=metal('聚与散 · 暖金球面',True);alloy=metal('聚与散 · 拉丝银灰')
# Shop glazing. Allow sight lines to the recessed display and transmission of sunlight.
matGlass=bpy.data.materials.new('W街 · 展窗玻璃');matGlass.use_nodes=True
t=matGlass.node_tree;bs=t.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=.075
bs.inputs['Base Color'].default_value=(.165,.187,.20,1);bs.inputs['Metallic'].default_value=.57
tr=node(t,'ShaderNodeBsdfTransparent',0,-220);tr.inputs[0].default_value=(.85,.907,.894,1)
mx=node(t,'ShaderNodeMixShader',220,30);mx.inputs[0].default_value=.59
attach(t,bs.outputs[0],mx.inputs[1]);attach(t,tr.outputs[0],mx.inputs[2]);attach(t,mx.outputs[0],t.nodes.get('Material Output').inputs[0])
matLed=bpy.data.materials.new('W街 · 展柜暖光');matLed.use_nodes=True
bs=matLed.node_tree.nodes.get('Principled BSDF');bs.inputs['Emission Color'].default_value=(1,.806,.54,1);bs.inputs['Emission Strength'].default_value=22
for n,k,num in w['parts']:
 a=np.load(f'mesh/{k}.npz');v,f,c=a['v'],a['f'],a['c']

 me=bpy.data.meshes.new(n);me.vertices.add(len(v));me.vertices.foreach_set('co',v.reshape(-1));me.loops.add(f.size);me.loops.foreach_set('vertex_index',np.ascontiguousarray(f.reshape(-1)))
 me.polygons.add(len(f));me.polygons.foreach_set('loop_start',np.arange(0,f.size,3,dtype='i4'))
 for m in mats:me.materials.append(m)
 if k in (14,18,168):
  for slot in (0,1,3,5,6,7):
   if not np.any(c[:,3]==slot):continue
   fog=mats[slot].copy();fog.name='远距空气透视 '+str(k)+' / '+str(slot)
   t=fog.node_tree
   # Camera position minus shading point, projected onto the ground.
   geom=node(t,'ShaderNodeNewGeometry',-1850,830)
   camera=node(t,'ShaderNodeCameraData',-1780,600)
   ray=node(t,'ShaderNodeVectorMath',-1400,670);ray.operation='SCALE'
   attach(t,geom.outputs['Incoming'],ray.inputs[0]);attach(t,camera.outputs['View Distance'],ray.inputs['Scale'])
   horiz=scalevec(t,ray.outputs[0],-1170,720,(1,1,0))
   length=node(t,'ShaderNodeVectorMath',-970,740);length.operation='LENGTH';attach(t,horiz,length.inputs[0])
   ramp=node(t,'ShaderNodeMapRange',-740,750);ramp.interpolation_type='SMOOTHSTEP';ramp.clamp=True
   ramp.inputs[1].default_value=1280;ramp.inputs[2].default_value=2270
   attach(t,length.outputs['Value'],ramp.inputs[0])
   cameraOnly=node(t,'ShaderNodeMath',-350,660);cameraOnly.operation='MULTIPLY'
   path=node(t,'ShaderNodeLightPath',-610,460)
   attach(t,path.outputs[0],cameraOnly.inputs[1]);attach(t,ramp.outputs[0],cameraOnly.inputs[0])
   mix=node(t,'ShaderNodeMixShader',410,300);emit=node(t,'ShaderNodeEmission',80,470)
   emit.inputs[0].default_value=(1.43,1.72,1.96,1)
   attach(t,cameraOnly.outputs[0],mix.inputs[0]);attach(t,t.nodes.get('Principled BSDF').outputs[0],mix.inputs[1]);attach(t,emit.outputs[0],mix.inputs[2])
   attach(t,mix.outputs[0],t.nodes.get('Material Output').inputs[0])
   me.materials[slot]=fog
 if k in (66,67):
  stone=mats[0].copy();stone.name='三食堂 · 暖灰真石漆 '+str(k)
  t=stone.node_tree;bs=t.nodes.get('Principled BSDF')
  bs.inputs['Roughness'].default_value=.82
  pos=node(t,'ShaderNodeNewGeometry',-1350,530).outputs['Position']
  grain=texture(t,pos,-1140,530,43,3.6)
  tone=chan(t,-860,530,[(.31,(.58,.55,.5)),(.66,(1.1,1.07,1.02))])
  attach(t,grain,tone.inputs[0])
  base=next(a for a in t.nodes if a.type=='ATTRIBUTE').outputs['Color']
  attach(t,tint(t,base,tone.outputs[0],-512,480,.54),bs.inputs['Base Color'])
  bump=node(t,'ShaderNodeBump',-356,680);bump.inputs['Strength'].default_value=.31;bump.inputs['Distance'].default_value=.004
  attach(t,grain,bump.inputs['Height']);attach(t,bump.outputs[0],bs.inputs['Normal'])
  me.materials[0]=stone
 if k==160:me.materials.append(matGlass);me.materials.append(matLed)
 me.polygons.foreach_set('material_index',np.ascontiguousarray(c[:,3],dtype='i4'))
 col=me.color_attributes.new(name='Albedo',type='FLOAT_COLOR',domain='FACE')
 colors=np.ones((len(c),4),'f4');colors[:,:3]=(c[:,:3]/255)**2.2
 col.data.foreach_set('color',colors.reshape(-1));me.update()
 if k<21 or k>=40:me.polygons.foreach_set('use_smooth',np.zeros(len(f),dtype=bool))
 if '浅蓝池水' in n:
  pool=mats[4].copy();pool.name='池水 · 天光与水纹'
  sh=pool.node_tree.nodes.get('Principled BSDF');sh.inputs['Roughness'].default_value=.219
  sh.inputs['Coat Weight'].default_value=.245
  me.materials[1]=pool
 if '铜雕' in n:
  mat=mats[5].copy();mat.name='铜像 · 旧铜'
  sh=mat.node_tree.nodes.get('Principled BSDF');sh.inputs['Roughness'].default_value=.386
  me.materials[5]=mat
 if k==71:
  me.materials[5]=bronze
  me.polygons.foreach_set('use_smooth',np.ones(len(f),dtype=bool))
 if 72<=k<=111:
  me.materials[5]=alloy
  bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00013)
  bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.normal_update()
  for e in bm.edges:e.smooth=e.is_manifold and e.calc_face_angle(0)<.54
  for ff in bm.faces:ff.smooth=True
  bm.to_mesh(me);bm.free();me.update()
 if '保安亭' in n or '摆闸' in n:
  glass=bpy.data.materials.new(n+' · 玻璃');glass.use_nodes=True;t=glass.node_tree
  bs=t.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(.16,.41,.48,1) if '摆闸' in n else (.17,.27,.31,1)
  bs.inputs['Metallic'].default_value=.22;bs.inputs['Roughness'].default_value=.128
  tr=t.nodes.new('ShaderNodeBsdfTransparent');tr.inputs[0].default_value=(.71,.92,.944,1)
  mix=t.nodes.new('ShaderNodeMixShader');mix.inputs[0].default_value=.805 if '摆闸' in n else .736
  t.links.new(bs.outputs[0],mix.inputs[1]);t.links.new(tr.outputs[0],mix.inputs[2]);t.links.new(mix.outputs[0],t.nodes.get('Material Output').inputs[0])
  me.materials[1]=glass
 if 46<=k<=51:
  gold=mats[5].copy();gold.name='校名 · 金箔';node0=gold.node_tree.nodes.get('Principled BSDF');node0.inputs['Metallic'].default_value=.46;node0.inputs['Roughness'].default_value=.235;me.materials[5]=gold
 if k<21 or k>=40:
  ob=obj(n,me,n.split(' / ')[0])
  if 72<=k<=111:
   mod=ob.modifiers.new('折面收边','BEVEL');mod.limit_method='ANGLE';mod.angle_limit=.56;mod.width=.012;mod.segments=3;mod.harden_normals=True
 else:protos.append(me)
cut=set(json.load(open('clear.json')))
for j,(x,y,h,k,a) in enumerate(w['trees']):
 if j in cut:continue
 o=obj('JL-%05d'%j,protos[k],'15 | 植被 · '+w['species'][k]);o.location=((x-1118)/1.08,(923-y)/1.08,0);o.rotation_euler.z=a;o.scale=(h*.1,)*3
cam=obj('FPV • 60p',bpy.data.cameras.new('全画幅'), '00 | 摄影');s.camera=cam;cam.data.clip_start=.18;cam.data.clip_end=5500;cam.rotation_mode='QUATERNION'
data=json.load(open('camera.json'));last=None
for j,(p,r,u,b,ang) in enumerate(data,1):
 q=Matrix((r,u,b)).transposed().to_quaternion()
 if last and q.dot(last)<0:q.negate()
 cam.rotation_quaternion=q;cam.location=p;cam.data.lens=18/math.tan(math.radians(ang/2))
 cam.keyframe_insert('location',frame=j);cam.keyframe_insert('rotation_quaternion',frame=j);cam.data.keyframe_insert('lens',frame=j)
 last=q
for owner in (cam,cam.data):
 for layer in owner.animation_data.action.layers:
  for strip in layer.strips:
   for bag in strip.channelbags:
    for fc in bag.fcurves:
     for key in fc.keyframe_points:key.interpolation='LINEAR'
beats=json.load(open('timing.json',encoding='utf8'))
for sec,n in beats:s.timeline_markers.new(n,frame=round(sec*60)+1)
s.render.use_sequencer=False
s['开场时间']='第 91 帧穿过南门双柱 · 第 211 帧掠过聚与散'
s['模型依据']='2023 总图描线，三食堂参考 A9907 建施 2/4/5/6，改造后外观及宿舍层高部分推定。'
for tag,eye,look in [('核对·W街文创店',(938,405,2.34),(922,399,2.36),),('核对·食堂正向',(966,427,20),(968,373,7)),('核对·北区楼号',(1000,407,312),(1000,407,0)),('核对·附中与西区',(214,856,490),(214,856,0)),('核对·西南路口',(600,1155,5),(591,1137,3)),('核对·图书馆格栅',(1132,776,21),(1118,780.8,20.95)),('核对·楼角',(1070,989,32),(1045,987,2)),('核对·田径场',(1340,454,324),(1340,454,0))]:
 c=obj(tag,bpy.data.cameras.new(tag),'00 | 检查机位');c.location=((eye[0]-1118)/1.08,(923-eye[1])/1.08,eye[2]);c.rotation_euler=(Vector(((look[0]-1118)/1.08,(923-look[1])/1.08,look[2]))-c.location).to_track_quat('-Z','Y').to_euler();c.data.lens=21.45;c.data.clip_end=5000
def westpos(u,v,z):
 a=-.528
 return ((482+math.cos(a)*u-math.sin(a)*v-1118)/1.08,(923-905-math.sin(a)*u-math.cos(a)*v)/1.08,z)
for tag,eye,look,mm in [('西门 · 街景正面',(-38.14,-7.84,2.62),(-2,0,3.15),19.1),('西门 · 出口近景',(-19,-7.9,2.33),(-2.9,-12.41,3.42),24),('西门 · 双翼',(-31,.28,2.29),(-3,.15,3.5),22.6),('西门 · 入口近景',(-18,-1.6,2.14),(-2.5,11.44,3.28),29)]:
 co=obj(tag,bpy.data.cameras.new(tag),'00 | 检查机位');co.location=westpos(*eye)
 co.rotation_euler=(Vector(westpos(*look))-co.location).to_track_quat('-Z','Y').to_euler();co.data.lens=mm;co.data.clip_end=5500
s.frame_set(1)
for scr in bpy.data.screens:
 for ar in scr.areas:
  for editor in ar.spaces:
   if editor.type=='FILE_BROWSER' and editor.params:
    editor.params.directory=b'//'
  if ar.type=='VIEW_3D':
   space=ar.spaces.active;space.clip_end=6000;space.region_3d.view_perspective='CAMERA';space.overlay.show_overlays=False;space.shading.color_type='VERTEX'
s['资料']='校方九里总图与参考照片 · 建筑高度和绿化为推定 · 标题后期合成'
s.world.name='九里 · 晴昼 · 天空'
s['项目名称']='西南交通大学九里校区 · 九里晴昼'
s['当前版本']='交大路 99 号 · 九里西门实景重建'
s['资料边界']='西门基于用户提供的百度街景与实景图重建，非测绘尺寸。校外街区为示意。网架轴线 30 m 见方。'
s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.045
bpy.context.preferences.filepaths.save_version=1
bpy.ops.wm.save_as_mainfile(filepath=str(Path('Jiuli_South.blend').resolve()),compress=True)
