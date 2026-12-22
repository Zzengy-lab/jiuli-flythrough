import moderngl as gl,numpy as np,os,json,sys,time,subprocess as sp
from pathlib import Path
from PIL import Image
from math import *
root=Path(__file__).resolve().parent
os.chdir(root)
w=json.load(open('world.json',encoding='utf8'));cam=json.load(open('camera.json'));cut=set(json.load(open('clear.json')))
ctx=gl.create_standalone_context(require=430);print(ctx.info['GL_RENDERER'],flush=True)
W=int(os.getenv('WIDTH','2560'));H=W*9//16
vert="""#version 430
layout(location=0) in vec3 p;layout(location=1) in vec3 no;layout(location=2) in vec4 tint;
layout(location=3) in vec4 offset;layout(location=4) in vec2 rot;
uniform mat4 vp;uniform mat4 light;
out vec3 P,N;out vec4 C;out vec3 S;
void main(){
 mat2 R=mat2(rot.x,rot.y,-rot.y,rot.x);
 P=vec3(R*p.xy,p.z)*offset.w+offset.xyz;
 N=vec3(R*no.xy,no.z);
 C=tint;
 S=(light*vec4(P,1)).xyz*.5+.5;
 gl_Position=vp*vec4(P,1);
}"""
common="""
uniform vec3 eye;uniform mat3 basis;uniform sampler2D noiseTex;
uniform float sec;
const vec3 sun=normalize(vec3(-.45,-.72,.79));
float noise2(vec2 p){return texture(noiseTex,p/256.).x;}
float fbm(vec2 p){return noise2(p)*.55+.26*noise2(p*2.14)+.13*noise2(p*4.31)+.06*noise2(p*9.3);}
vec3 sky(vec3 d){
 float y=clamp(d.z,0.,1.);
 float k=clamp(dot(d,sun),0.,1.);
 vec3 c=mix(vec3(.82,.897,.933),vec3(.17,.50,.839),pow(y,.56));
 vec2 a=d.xy/(y+.05)*1.95+sec*.006;
 float q=fbm(a);
 c=mix(c,vec3(1.,.984,.966)*(.84+.21*fbm(a+.1)),.88*smoothstep(.51,.715,q)*smoothstep(.013,.16,y));
 return c+vec3(1,.891,.727)*(.14*pow(k,6.)+.67*pow(k,55.)+pow(k,750.));
}
"""
fs="""#version 430
in vec3 P,N;in vec4 C;in vec3 S;
uniform sampler2DShadow sh;
uniform sampler2D lake;uniform vec2 dims;
out vec4 frag;uniform int passid;
"""+common+"""
float vis(vec3 n){
 if(max(abs(S.x-.5),abs(S.y-.5))>.497)return .86;
 float bias=.000078+.000255*(1.-abs(dot(n,sun)));
 return .25*(texture(sh,vec3(S.xy+vec2(-.54,-.54)/8192.,S.z-bias))+texture(sh,vec3(S.xy+vec2(.54,-.54)/8192.,S.z-bias))+texture(sh,vec3(S.xy+vec2(-.54,.54)/8192.,S.z-bias))+texture(sh,vec3(S.xy+vec2(.54,.54)/8192.,S.z-bias)));
}
void main(){
 if(passid==1 && P.z<-.65)discard;
 vec3 n=normalize(N);vec3 D=P-eye;float dist=length(D);D/=dist;
 if(dot(n,D)>0.)n=-n;
 int m=int(C.w+.5);if(m==8)discard;if(m==9){frag=vec4(1.,.94,.79,1.);return;}
 float v=vis(n);float light=max(0.,dot(n,sun));float up=n.z*.5+.5;
 vec3 c=C.rgb;
 float nn=fbm(vec2(P.x*.71+P.y*.63,P.z*.91+P.y*.44-P.x*.44));
 vec3 amb=vec3(.391,.470,.561)*(.76+.37*up);
 if(m==2){
  amb*=vec3(.92,.99,.84);light=light*.39+.35;
  c*=.60+.54*nn+.23*noise2((P.xy+P.z)*6.5);
 }else if(m==3){
  c*=.61+.35*nn+.33*fbm(P.xy*.122);
 }else if(m==6||m==0){
  c*=.927+.092*nn+.056*noise2(vec2(P.x-P.y,P.z+P.x+P.y)*14.);
 }
 c*=sqrt(amb*amb+vec3(1.11,.954,.788)*light*v);
 vec3 rd=reflect(D,n);float fr=pow(1.-abs(dot(D,n)),3.);
 if(m==1||m==5){
  vec3 e=sky(rd);
  if(rd.z<0.)e=mix(vec3(.165,.235,.224),e,exp(11.*rd.z)*.78);
  if(P.y< -174. && c.r>.52 && c.g>.34 && c.b<.30 && m==5)c=vec3(1.16,.87,.265);else c=mix(c,e,(m==5?.31:.176)+fr*.42)+vec3(1.,.9,.72)*v*pow(max(dot(sun,rd),0.),171.)*.64;
  if(m==5 && abs(P.x)<10. && abs(P.y+120.37037)<5.4 && P.z>.81){
    float warm=smoothstep(-.56,.47,rd.z-.157);
    float glint=pow(max(dot(sun,rd),0.),58.);
    if(C.r>C.b*1.45){
      c=vec3(.795,.559,.308)*(.32+.57*warm+.25*light*v+.09*nn)+vec3(.82,.67,.48)*glint;
    }else if(C.r>.51){
      c=mix(vec3(.334,.265,.244),vec3(.747,.761,.771),warm)*(.82+.16*nn+.134*light*v);
      c+=.119*vec3(1.,.954,.887)*glint+vec3(.043*fbm(P.xz*8.));
    }
  }
 }else if(m==4){
  vec2 uv=gl_FragCoord.xy/dims;
  vec2 f=P.xy*vec2(1.44,5.)+sec*vec2(.39,-.75);
  vec2 ripple=vec2(fbm(f),fbm(f*.8+13.5))-.5;
  vec3 ref=texture(lake,uv+ripple*vec2(.019,.052)*min(1.,84./dist)).rgb;
  c=mix(vec3(.073,.327,.314)*(.68+.26*v)+ripple.y*.087,ref,.29+.66*fr);
  c+=pow(max(dot(sun,normalize(rd+vec3(ripple*.18,0))),0.),650.)*.7;
 }
 if(m==1 && P.x>48. && P.x<118. && P.y>457. && P.y<520. && P.z<.25){
   vec2 f=P.xy*vec2(2.7,6.)+sec*vec2(.49,-.56);
   float r=fbm(f);float wave=fbm(f*.63+r*3.);
   c=mix(c,C.rgb*(.66+.35*v),.55)+.18*(wave-.41)+vec3(.10,.14,.14)*smoothstep(.61,.72,r);
 }
 float mist=1.-exp(-pow(dist*.00091,1.67)*mix(1.,.385,smoothstep(.07,.53,-D.z)));
 c=mix(c,vec3(.828,.881,.934),mist);
 frag=vec4(c,1.);
}"""
screen="""#version 430
out vec2 uv;
void main(){uv=vec2(gl_VertexID==1?2.:0.,gl_VertexID==2?2.:0.);gl_Position=vec4(uv*2.-1.,1.,1.);}
"""
bgfrag="""#version 430
in vec2 uv;out vec4 frag;
"""+common+"""
void main(){frag=vec4(sky(normalize(basis*vec3(uv*2.-1.,1.))),1.);}"""
post="""#version 430
in vec2 uv;out vec4 frag;
uniform sampler2D col,depth,prior,card;
uniform int useLast;
uniform vec2 delta;
uniform mat4 inv,prev;
uniform float opacity,slide;
float Z(vec2 t){return texture(depth,t).x;}
void main(){
 vec3 c=texture(col,uv).rgb;
 float d=Z(uv);vec4 pos=inv*vec4(uv*2.-1.,d*2.-1.,1.);
 float z=.2/(1.00004-d);float ao=0.;
 if(d<.99997){
  float r=clamp(960./z,2.,42.);
  for(int i=0;i<16;i++){
   float a=2.39996*i;
   vec2 off=vec2(sin(a),cos(a))*delta*r*(float(i)+1.)/16.;
   float x=.2/(1.00004-Z(uv+off));
   float b=(z-x)/max(.42,min(z*.063,5.));
   ao+=smoothstep(.022,.27,b)*(1.-smoothstep(.27,2.2,b));
  }
  c*=1.-.024*ao;
 }
 if(useLast>0)c=mix(texture(prior,uv).rgb,c,1./float(useLast+1));
 frag=vec4(c,d);
}"""
last="""#version 430
in vec2 uv;out vec4 frag;
uniform sampler2D src,card;uniform vec2 delta;uniform float opacity,slide;
void main(){
 vec2 t=vec2(uv.x,1.-uv.y);
 vec3 c=texture(src,t).rgb;
 vec3 around=(texture(src,t+delta*vec2(.7,.7)).rgb+texture(src,t-delta*vec2(.7,.7)).rgb+texture(src,t+delta*vec2(.7,-.7)).rgb+texture(src,t+delta*vec2(-.7,.7)).rgb)*.25;
 c=mix(c,around,.32);
 vec3 q=c*vec3(1.055,1.019,.978);
 float grey=dot(q,vec3(.299,.587,.114));q=mix(vec3(grey),q,1.11);
 q=(q-.475)*1.093+.475;
 q-=max(q-.895,0.)*.48;
 q*=1.033-.18*dot(uv-.5,uv-.5);
 if(opacity>0.){
  vec4 label=texture(card,vec2(uv.x,uv.y-slide));
  q=mix(q,label.rgb,label.a*opacity);
 }
 frag=vec4(q,1.);
}
"""
def pg(v,f):return ctx.program(vertex_shader=v,fragment_shader=f)
scene=pg(vert,fs);shadow=pg(vert,'#version 430\nvoid main(){}')
def scr(f):
 p=pg(screen,f);return p,ctx.vertex_array(p,[])
bg,bgv=scr(bgfrag);fx,fxv=scr(post);end,ev=scr(last)
def tex(a,dtype='f1',ch=4):
 t=ctx.texture(a,ch,dtype=dtype);t.repeat_x=t.repeat_y=False;return t
def depth(a):
 t=ctx.depth_texture(a);t.repeat_x=t.repeat_y=False;t.compare_func='';return t
def fbo(a):
 t=tex(a);d=depth(a);return ctx.framebuffer([t],d),t,d
sh=depth((8192,8192));sh.compare_func='<=';sf=ctx.framebuffer(depth_attachment=sh)
size=(W,H);main,col,z=fbo(size);rf,lake,_=fbo((W//2,H//2))
aa=[tex(size,'f4') for j in range(2)];afb=[ctx.framebuffer([t]) for t in aa]
final=tex(size);dest=ctx.framebuffer([final])
ns=ctx.texture((256,256),1,np.random.default_rng(10).integers(0,256,(256,256),'u1').tobytes());ns.build_mipmaps()
ns.use(0);sh.use(1);lake.use(2);col.use(3);z.use(4)
for p in (scene,bg,fx,end):
 for a,k in [('noiseTex',0),('sh',1),('lake',2),('col',3),('depth',4),('prior',5),('card',6),('src',7)]:
  if a in p:p[a].value=k
 if 'delta' in p:p['delta'].value=(1/W,1/H)
def mat(p,k,a):p[k].write(np.asarray(a,dtype='f4').T.copy().tobytes())
def unit(a):return a/np.linalg.norm(a)
sun=unit(np.array([-.45,-.72,.79]));sx=unit(np.cross([0,0,1],sun));sy=np.cross(sun,sx)
light=np.eye(4);light[:3,:3]=np.array([sx/826,sy/826,-sun/1080]);light[:3,3]=light[:3,:3]@[132,-277,0];mat(scene,'light',light);mat(shadow,'vp',light)
groups=[];trees=np.array([a for j,a in enumerate(w['trees']) if j not in cut]);trees[:,:2]=(trees[:,:2]-[1118,923])*[1/1.08,-1/1.08]
from scipy.spatial import cKDTree
track=cKDTree(np.array([a[0] for a in cam]))
dist=track.query(np.c_[trees[:,:2],trees[:,2]*.7])[0]
def add(v,f,c,O,k):
 v=v[f];n=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]);n/=np.maximum(1e-8,np.linalg.norm(n,axis=1)[:,None])
 a=np.empty((len(f),3,10),'f4');a[:,:,:3]=v;a[:,:,3:6]=n[:,None,:];a[:,:,6:]=c[:,None,:]*[1/255,1/255,1/255,1]
 V=ctx.buffer(a);inst=ctx.buffer(O.astype('f4'));b='4f 2f /i';s=ctx.vertex_array(scene,[(V,'3f 3f 4f','p','no','tint'),(inst,b,'offset','rot')])
 shad=ctx.vertex_array(shadow,[(V,'3f 28x','p'),(inst,b,'offset','rot')])
 groups.append((s,shad,inst,O,k))
for name,k,num in w['parts']+json.load(open('plus.json',encoding='utf8')):
 a=np.load(f'mesh/{k}.npz');v,f,c=a['v'],a['f'],a['c']
 if (k<21 or k>=40):add(v,f,c,np.array([[0,0,0,1,1,0]],'f4'),k)
 else:
  for far in [False,True]:
   A=trees[(trees[:,3]==k-21)&((dist>109)==far)]
   if not len(A):continue
   O=np.array([[x,y,0,h/10,cos(a),sin(a)] for x,y,h,_,a in A],'f4')
   mask=np.full(len(f),True)
   rng=np.random.default_rng(k)
   weight=np.where(c[:,3]==2,1,.36)
   prob=min(1.,(430 if far else 4600)/len(f))
   if k==31 and not far:prob=1.0
   mask=(rng.random(len(f))<prob*weight) | ((c[:,3]!=2) & (np.arange(len(f))<152))
   ids=np.where(mask)[0];v2=v[f[ids]].copy()
   leaf=c[ids,3]==2;pts=v2[leaf];center=pts.mean(axis=1)[:,None,:]
   if k==31 and not far:v2=v[f].copy();ids=np.arange(len(f));leaf=c[:,3]==2;pts=v2[leaf];center=pts.mean(axis=1)[:,None,:]
   v2[leaf]=center+(pts-center)*min(9 if far else 4.5,(.87/prob)**.49)
   add(v2.reshape(-1,3),np.arange(v2.size//3).reshape(-1,3),c[ids],O,k)
ctx.enable(gl.DEPTH_TEST);sf.use();sf.clear(depth=1)
for s,sd,I,O,k in groups:
 if k!=15:sd.render(instances=len(O))
ctx.finish();print('shadows ready',flush=True)
def view(data,flip,jitt):
 p,r,u,b,angle=data
 R=np.array([r,u,b]);eye=np.array(p)
 if flip:R[:,2]*=-1;eye[2]=-1.36-eye[2]
 t=tan(radians(angle/2));A=np.eye(4);A[:3,:3]=R;A[:3,3]=-R@eye
 B=np.array([[1/t,0,jitt[0]/W,0],[0,16/9/t,jitt[1]/H,0],[0,0,-1.00008,-.400016],[0,0,-1,0]])
 vp=B@A
 fb=rf if flip else main;fb.use();fb.clear(depth=1)
 ctx.disable(gl.DEPTH_TEST)
 mat(bg,'basis',R.T@np.diag([t,t*9/16,-1]));bgv.render(vertices=3);ctx.enable(gl.DEPTH_TEST)
 scene['eye'].value=tuple(eye);scene['passid'].value=int(flip);scene['dims'].value=size;mat(scene,'vp',vp)
 for s,sd,I,O,k in groups:
  if k==15:continue
  if (k<21 or k>=40):s.render();continue
  pos=(O[:,:3]-eye+[0,0,6])@R.T
  dz=-pos[:,2];use=(dz>-11)&(abs(pos[:,0])<dz*t+16)&(abs(pos[:,1])<dz*t*.5625+16)
  A=O[use]
  if len(A):I.write(A);s.render(instances=len(A))
 if not flip:groups[15][0].render()
 return vp
cards=[]
if Path('cards.json').exists():
 for a,b,f in json.load(open('cards.json',encoding='utf8')):
  im=Image.open(f).convert('RGBA')
  t=tex(im.size);t.write(im.tobytes());t.build_mipmaps();cards.append((a,b,t))
prev=np.eye(4);prevnum=None;j=0
def render(idx,ss=1):
 global prev,prevnum,j
 t=idx/60;scene['sec'].value=t;bg['sec'].value=t
 if idx<900 or idx>=2300 or 1452<=idx<1916:
  view(cam[idx],True,(0,0))
 for z0 in range(ss):
  j+=1
  vp=view(cam[idx],False,[(.25,.75),(-.25,-.75),(.75,-.25),(-.75,.25)][j%4])
  ctx.disable(gl.DEPTH_TEST);afb[j%2].use();aa[1-j%2].use(5);
  fx['useLast'].value=z0;fxv.render(vertices=3);prev=vp;prevnum=idx
 dest.use();aa[j%2].use(7);end['opacity'].value=0.
 for a,b,card in cards:
  if a<=t<b:
   card.use(6);q=min(1,(t-a)/(.115 if a==0 else .22 if a<2 else .43),(b-t)/(.185 if a==0 else .31 if a<2 else .45));end['opacity'].value=q*q*(3-2*q);end['slide'].value=.018*max(0,1-(t-a)/(.23 if a==0 else .33 if a<2 else .54))**3
 ev.render(vertices=3)
 return dest.read(components=3,alignment=1)
if __name__=='__main__':
 out=Path(os.getenv('LIVE','draft'));out.mkdir(exist_ok=True)
 tic=time.time()
 for i,arg in enumerate(sys.argv[1:]):
  k=int(arg);raw=render(k-1,4);Image.frombytes('RGB',size,raw).save(out/f'{k:04d}.png',compress_level=1)
  print(k,round(time.time()-tic,2),flush=True)
