from math import *
import numpy as np,random,os,json,time,sys
from shapely.geometry import Point,LineString,Polygon,box as rect
from shapely import constrained_delaunay_triangles,orient_polygons,union_all,contains_xy,prepare
from shapely.affinity import rotate
from scipy.interpolate import CubicSpline
from pathlib import Path
R=random.Random(1896); u=R.uniform; pick=R.choice
S=100/108
if __name__=='__main__' and Path(sys.argv[0]).name=='model.py':
 import runpy
 runpy.run_path(str(Path(__file__).with_name('survey.py')),run_name='__main__')
 raise SystemExit
ROOT=Path('mesh'); ROOT.mkdir(exist_ok=True)
parts=[]; lots=[]; blocks=[]; paths=[];trees=[]; roads=[];exclude=[]
def rgb(h):return ((h>>16)&255,(h>>8)&255,h&255)
def tone(h,v):return sum(min(255,int(k*v))<<i for i,k in zip([16,8,0],rgb(h)))
def begin(n):
 global V,F,C,name
 V=[];F=[];C=[];name=n
def save(proto=False):
 if not F:return
 v=np.asarray(V,'f4')
 if not proto:v[:,:2]-=[1118,923]
 v*=np.array([S,-S,1])
 f=np.array(F,'i4')[:,::-1]
 c=np.array(C,'u1')
 k=len(parts)
 np.savez(ROOT/f'{k}.npz',v=v,f=f,c=c)
 parts.append((name,k,len(f)))
def tri(a,b,c,h,m=0):
 i=len(V);V.extend([a,b,c]);F.append((i,i+1,i+2));C.append((*rgb(h),m))
def quad(a,b,c,d,h,m=0):
 i=len(V);V.extend([a,b,c,d]);F.extend([(i,i+1,i+2),(i,i+2,i+3)]);C.extend([(*rgb(h),m)]*2)
def box(x,y,z,w,d,h,col,m=0,a=0):
 c=cos(a);s=sin(a);l=w*c*.5;b=w*s*.5;j=-s*d*.5;k=c*d*.5
 i=len(V)
 p=((x-l-j,y-b-k),(x+l-j,y+b-k),(x+l+j,y+b+k),(x-l+j,y-b+k))
 V.extend((X,Y,Z) for Z in [z,z+h] for X,Y in p)
 F.extend((i+t,i+(t+1)%4,i+4+(t+1)%4) for t in range(4))
 F.extend((i+t,i+4+(t+1)%4,i+4+t) for t in range(4))
 F.extend([(i+4,i+5,i+6),(i+4,i+6,i+7),(i,i+2,i+1),(i,i+3,i+2)])
 C.extend([(*rgb(col),m)]*12)
def line(p,q,z,w,h,col,m=0):
 x,y=p;X,Y=q;box((x+X)/2,(y+Y)/2,z,hypot(X-x,Y-y),w,h,col,m,atan2(Y-y,X-x))
def stroke(points,z,w,h,col,m=0):
 for p,q in zip(points,points[1:]):line(p,q,z,w,h,col,m)
def poly(g,z,h,m=0,depth=0):
 for tr in constrained_delaunay_triangles(g).geoms:
  pp=list(tr.exterior.coords)[:3]
  if not tr.exterior.is_ccw:pp.reverse()
  tri(*[(x,y,z) for x,y in pp],h,m)
 if depth:
  for item in getattr(g,'geoms',[g]):
   sh=orient_polygons(item)
   for part in [sh.exterior,*sh.interiors]:
    for (x,y),(X,Y) in zip(part.coords,part.coords[1:]):quad((x,y,z-depth),(X,Y,z-depth),(X,Y,z),(x,y,z),h,m)
def pipe(p,q,r,Rr,col,m=0,n=7):
 x,y,z=p;X,Y,Z=q;a=atan2(Y-y,X-x);b=atan2(hypot(Y-y,X-x),Z-z)
 A=cos(a);B=sin(a);E=cos(b);D=sin(b)
 i=len(V)
 for j in range(n):
  t=2*pi*j/n;dx=A*cos(t)*E-B*sin(t);dy=B*cos(t)*E+A*sin(t);dz=-D*cos(t)
  V.extend([(x+dx*r,y+dy*r,z+dz*r),(X+dx*Rr,Y+dy*Rr,Z+dz*Rr)])
  k=i+j*2;l=i+(j+1)%n*2;F.extend([(k,l,l+1),(k,l+1,k+1)])
 C.extend([(*rgb(col),m)]*(2*n))
def cyl(x,y,z,r,h,col,m=0,n=24):
 poly(Point(x,y).buffer(r,quad_segs=n//4),z+h,col,m,h)
def ring(x,y,r,w,z,col):
 poly(Point(x,y).buffer(r,quad_segs=32).difference(Point(x,y).buffer(r-w,quad_segs=32)),z,col)
def ball(x,y,z,rx,ry,rz,col,m=0,n=10):
 i=len(V);k=n//2
 for j in range(k+1):
  a=pi*(j/k-.5)
  for l in range(n):
   t=l*2*pi/n;V.append((x+rx*cos(t)*cos(a),y+ry*sin(t)*cos(a),z+rz*sin(a)))
   a0=i+j*n+l;b=i+j*n+(l+1)%n
   if j<k:F.extend([(a0,b,b+n),(a0,b+n,a0+n)]);C.extend([(*rgb(col),m)]*2)
white=0xe9e5d9;trim=0xb8b2a5;steel=0x596469;dark=0x29363d;glass=0x325369;brick=0xac7969
def local(x,y,a):
 c=cos(a);s=sin(a)
 def B(l,t,z,w,d,h,H,m=0):box(x+c*l-s*t,y+s*l+c*t,z,w,d,h,H,m,a)
 return B
def lot(x,y,w,d,a=0):
 g=rotate(rect(x-w/2,y-d/2,x+w/2,y+d/2),a,origin=(x,y),use_radians=True);lots.append(g);return g
# Local coordinates use the map's positive south axis
rng=random.Random(615);rand=rng.uniform
def fan(B,x,y,z,side):
 B(x,y,z,.93,.437,.566,0xdcd8c9)
 B(x-.111,y+.23*side,z+.032,.528,.044,.494,0x625f57)
 for k in range(7):B(x-.111,y+.26*side,z+.096+k*.056,.52,.022,.022,0xc6c3b9)
 for t in [-.32,.32]:B(x+t,y,z-.083,.055,.62,.084,steel)
 B(x+.48,y,z-.2,.048,.088,.56,trim)
def bay(B,p,y,z,w,h,side,clr,full=False):
 # aluminium frame and three-part transom, interior blind behind recess
 def slat(x,d,t,l,r,c,material=0):B(p+x,y+side*d,z+t,l,.066,r,c,material)
 slat(0,.008,0,w+.12,h,0x19252a)
 slat(0,.069,.08,w-.07,h-.14,clr,1)
 mull=0x605f5d if full else 0xb6b8af
 for a in [-1,1]:slat(a*w*.492,.115,0,.075,h,mull)
 slat(0,.135,h*.775,w,.048,mull)
 for t in [-.245,.0,.245]:slat(w*t,.119,.03,.05,h-.07,mull)
 if rng.random()<.43:
  slat(rng.choice([-.375,.375])*w,.107,.087,.221*w,h*.704,rng.choice([0x665f50,0x434d4d,0x9b9887,0x495765,0x9badae]),1)
 if rng.random()<.12:
  slat(.107*w,.125,.08,w*.209,h*.68,0x1b2124)
 B(p,y+side*.18,z-.074,w+.21,.41,.098,0xa39e92)
def detailblock(x,y,w,d,n,a,typ,quality,z,fh):
 angle=radians(a);lot(x,y,w,d,angle);B=local(x,y,angle)
 h=n*fh;blocks.append((name,x,y,w,d,angle,h+z,z))
 dorm=name.startswith('05');low=name.startswith('01')
 tile=0xe0dbcc if low else (rng.choice([0xbdb4a7,0xd2c3b4,0xd9c9b8]) if dorm else rng.choice([0xd2c8bd,0xdecfc4,0xddd7ca,0xd7cbc1]))
 B(0,0,z,w-.64,d-.68,h,0x877e72)
 B(0,0,z+h-.09,w+.58,d+.54,.3,0xc8c3b9)
 B(0,0,z+h+.21,w-.18,d-.18,.087,rng.choice([0x83817a,0x89887f,0x9d9687]))
 for side in [-1,1]:
  B(0,side*(d*.5-.145),z+h+.24,w,.27,.69,tile)
  B(0,side*(d*.5-.145),z+h+.93,w+.07,.37,.09,trim)
  B(side*(w*.5-.145),0,z+h+.24,.27,d,.67,tile)
  B(side*(w*.5-.145),0,z+h+.91,.37,d,.09,trim)
  B(side*(w/2-.146),0,z,.32,d,h,tile)
  B(side*(w/2+.034),0,z+.14,.106,d,.88,0x957664)
  for f in range(n):
   B(side*(w/2+.048),0,z+f*fh+.92,.13,2.13,1.93,0x47565f,1)
   for k in range(3):B(side*(w/2+.12),k-1,z+f*fh+.91,.07,.07,2,trim)
  y0=side*(d/2-.14)
  N=round((w-1)/(3.52 if dorm else 4.28));pitch=(w-1)/N;win=pitch*(.684 if dorm else .761)
  B(0,y0,z,w,.42,.84,0x926857 if not low else 0xb6b2a9)
  for k in range(N+1):
   cx=-w/2+.5+k*pitch
   B(cx,y0,z,pitch-win,.33,h,tile)
   if k%3==1:
    B(cx,y0+.29*side,z,.108,.138,h,0x9d9f99)
    for f in range(n):B(cx,y0+.29*side,z+f*fh+1.3,.14,.18,.081,steel)
  for f in range(n):
   base=z+f*fh
   B(0,y0,base,w,.32,.94,tile if f else 0x9f7b6e)
   B(0,y0,base+fh-.65,w,.32,.65,tile)
   B(0,y0+.19*side,base+fh-.25,w,.12,.06,0xaaa099)
   for k in range(N):
    cx=(k-(N-1)*.5)*pitch
    clr=rng.choice([0x37454e,0x596164,0x455360,0x283338,0x4c585f,0x455563])
    bay(B,cx,side*(d/2-.316),base+.935,win,fh-1.57,side,clr,low)
    if f>0 and rng.random()<(.64 if dorm else .29):
     fan(B,cx+.42*win,y0+.39*side,base+.108,side)
   if dorm and side>0 and f>0:
    B(0,y0+.78,base-.064,w,1.52,.147,0xb5aea0)
    B(0,y0+1.48,base+.08,w,.21,.65,tile)
    for t in [.79,1.03]:B(0,y0+1.48,base+t,w,.048,.05,dark)
    for k in range(N*3+1):B(-w/2+k*w/(N*3),y0+1.48,base+.72,.042,.05,.36,dark)
    for k in range(N):B(-w/2+k*pitch+.46,y0+.84,base,.21,1.47,fh,tile)
  if w>23 and not dorm and z==0:
   B(0,y0+side*.61,.16,5.64,1.31,2.98,0x333d41,1)
   B(0,y0+side*1.47,3.1,7.5,3.43,.35,0xb3ae9a)
   for k in range(5):B((k-2)*1.14,y0+side*1.29,.18,.088,.14,2.98,0xc6c0ac)
   for k in [-1,1]:B(3.36*k,y0+side*2.59,0,.4,.4,3.12,0xc6bcb1)
   for k in range(3):B(0,y0+side*(2.51-k*.32),.095*k,6.54,4.95-.64*k,.114,trim)
 # waterproofing seams, risers, skylights, screened services and vents
 h+=z+.3
 for i in range(1,int(w/3)):
  B(-w/2+i*3,0,h,.038,d-.65,.021,0x686764)
 for j in range(1,int(d/3)):B(0,-d/2+3*j,h,w-.58,.049,.026,0x76756a)
 if w>15:
  ex=rand(-.18,.18)*w;ey=-d*.17
  B(ex,ey,h,5.3,4.84,2.74,tile);B(ex,ey,h+2.74,5.77,5.16,.193,trim)
  B(ex,ey+2.44,h,.98,.12,2.2,steel)
  for i in range(7):B(ex+1.45,ey+2.45,h+1.23+i*.118,1.51,.15,.068,steel)
  for j in range(rng.randint(2,5)):
   a=ex-2+j*1.42;b=d*.244
   B(a,b,h,1.29,1.56,.83,0xb4b3ac)
   B(a,b,h+.83,1.12,1.31,.052,steel)
   for i in range(5):B(a,b+i*.224-.448,h+.9,1.12,.069,.055,0xaaa9a2)
  for i in [0,.36]:B(0,i,h+.1,w*.71,.18,.18,0x919289,5)
  for j in [-1,1]:B(j*w*.34,1.6,h+.1,.36,3.25,.177,steel)
def tower():
 x,y=1118,923;lot(x,y,38,16)
 B=local(x,y,0)
 B(0,0,0,38,15.38,54.4,0x75695e)
 B(0,0,54.4,38.2,16.12,.35,0xb3ac9b)
 for side in [-1,1]:
  for k in range(15):
   z=2.15+3.47*k
   B(0,7.9*side,z-.28,38,.54,1.42,0xb09c8f)
   B(0,8.18*side,z-.285,38,.15,.075,0x766359)
   B(0,7.89*side,z+2.97,38,.53,.275,0xb09e90)
   for j in range(7):
    dx=(j-3)*5.19
    B(dx-2.596,side*7.96,z,.56,.495,3.37,0xae9d8c)
    bay(B,dx,side*7.722,z+1.13,4.63,1.88,side,rng.choice([0x5a5757,0x66615f,0x46434a,0x574f50]),True)
    if rng.random()<.61:fan(B,dx+rng.choice([-1.68,1.52]),8.48*side,z+.19,side)
   for s in [-1,1]:
    B(s*15.42,10*side,z,6.33,4.1,.18,0xd6d1c3)
    B(s*15.42,11.94*side,z+.21,6.33,.112,.28,0xbfb6a6)
    for r in [.58,1.08]:B(s*15.42,11.94*side,z+r,6.33,.066,.056,0x62645e)
    for r in range(13):B(s*(12.4+r*.5),11.94*side,z+.46,.046,.08,.64,0x6a655c)
  B(0,side*7.9,54.36,38,.54,.99,0xb59f8d)
  B(0,side*7.9,55.35,38,.65,.09,trim)
 for s in [-1,1]:
  for j in [-1,1]:
   x=1118+s*22.1;y=923+j*22;a=-s*j*radians(16);Q=local(x,y,a)
   lot(x,y,10.7,20.8,a);Q(0,0,0,10.7,20.8,58.95,0xe6e3d9)
   Q(0,0,58.95,10.97,21.1,.21,0xd3cdbf)
   Q(0,0,59.16,10.3,20.45,.08,0x88817a)
   for v in [-1,1]:
    Q(0,10.38*v,59.2,10.78,.23,.6,trim)
    Q(5.26*v,0,59.2,.23,20.7,.62,trim)
   # inner face, arrow slit glazing, outer stair gallery
   for f in range(16):
    level=2+f*3.49
    Q(-s*5.375,j*3,level+.68,.079,1.02,1.72,0x2b3239,1)
    Q(-s*5.42,j*3,level+.59,.18,1.25,.11,trim)
    Q(-s*5.425,j*3,level+1.82,.067,1.05,.046,steel)
    Q(s*5.43,0,level,.22,18.9,2.76,0x514940)
    Q(s*5.55,0,level+.76,.12,18.5,1.93,0x424e54,1)
    Q(s*6.36,0,level-.18,2.11,19.02,.25,0xc1b9ac)
    Q(s*7.33,0,level+.065,.14,18.96,.48,0xc7c1b6)
    Q(s*7.33,0,level+1.11,.084,19,.075,0x514f4a)
    for i in range(21):Q(s*7.33,i*.93-9.3,level+.52,.071,.055,.61,steel)
    for i in range(13):Q(s*5.63,-9+1.5*i,level+.71,.12,.07,2.16,trim)
    for i in range(5):Q(s*7.26,-9.32+4.64*i,level,.31,.45,3.52,0xcec8ba)
    for i in [-1,1]:Q(s*6.28,i*9.36,level,1.87,.14,.83,0xd7cfc3)
    Q(s*2.78,j*10.51,level,.99,.19,3.53,0x394150,1)
    Q(s*2.78,j*10.63,level,1.04,.11,.102,0x726b67)
    Q(s*2.78,j*10.63,level+2.1,1,.11,.065,steel)
   for t in [-1,1]:
    Q(s*2.78+t*.58,10.55*j,1,.19,.36,57.3,0xcac4b6)
    for k in range(7):Q(t*5.37,-9+k*3,1,.04,.024,57.81,0xc1baaf)
   for i in range(4):Q(-s*5.37,0,12+i*11.4,.049,20.7,.027,trim)
   if s==1 and j==1:
    for k,char in enumerate('0号教学楼'):
     v0=len(V);textmesh(char,0,0,0,1.08,1.12,0x796339,'MaShanZheng-Regular.ttf')
     for v in range(v0,len(V)):
      l,_,h=V[v];V[v]=(x+cos(a)*(l+1.14)-sin(a)*10.635,y+sin(a)*(l+1.14)+cos(a)*10.635,22-k*1.36+h)
   for k in range(3):
    top=rand(61,66);pipe((x+k*1.35,y,58.9),(x+k*1.35,y,top),.07,.036,steel)
    for z in [59.55,60.2,61]:pipe((x+k*1.35-.36,y,z),(x+k*1.35+.36,y,z),.021,.021,steel)
   wing(1118+s*16,923+j*42,1118+s*32,923+j*42,12,4,0,2)
   wing(1118+s*33,923+j*42,1118+s*55,923+j*16,14,4,0,2)
   wing(1118+s*54,923+j*15,1118+s*29,923+j*15,14,4,0,2)
 for j in [-1,1]:
  B(0,j*41,5.13,32.48,7.42,.61,0xe2e0d5)
  for q in [-1,1]:
   B(q*14.72,j*41,0,2.47,7.6,5.7,0xdbd9ce)
   B(0,j*41+q*3.54,5.69,32.4,.4,1.37,0xd6d4c7)
   B(0,j*41+q*3.54,7.05,32.4,.46,.113,0xbcb7a8)
  for k in [-12,-6,0,6,12]:B(k,j*41,5.038,1.52,1.21,.112,0xa9aca4)
 B(0,12.8,4.6,30.7,9.7,.48,0xd3d0c8);B(0,10,.1,22,5,4.5,0x313531,1)
 for k in range(17):B(-10.4+k*1.3,12.56,.14,.066,.13,4.33,0xbab7ae,5)
 for k in [-13,-8,8,13]:B(k,15.8,0,.69,.68,4.6,0x484542)
 for k in range(8):B(0,19.2-k*.49,.14*k,28,1+k*.52,.145,0x918780)
 for i in range(24):B(0,21.5+i*.67,.112,27,.65,.034,0xb4aa96)
def lab():
 begin('17 · 轨道交通实验室 / 南侧入口')
 box(1187,329,0,68,6.5,12.14,0xb77657)
 for i in range(33):box(1154+i*2,332.3,0,.046,.07,11.98,0x765849)
 for j in range(9):box(1187,332.34,1.3+j*1.3,68,.084,.04,0x765849)
 box(1187,332,4.4,36.4,4.8,7.48,0x356172,1)
 for i in range(19):box(1169+i*2,334.46,4.5,.065,.142,7.39,steel)
 for i in range(6):box(1187,334.46,4.43+1.47*i,36.58,.12,.086,steel)
 for s in [-1,1]:
  box(1187+s*25,332.5,1.2,12.2,.24,2.45,glass,1)
  for i in range(26):box(1187+s*25+i*.45-5.64,332.7,1.16,.056,.15,2.6,steel)
  box(1187+s*6,334,0,1.25,3,4.58,0xdacbb5)
 box(1187,332.6,0,10.74,.4,4.4,0x253033,1)
 box(1177,339,0,21,1.25,2.37,0x6b6461)
 textmesh('轨道交通实验室',1177,339.64,.53,1.6,2.24,0xebe8d6,'MaShanZheng-Regular.ttf')
 save()

def block(x,y,w,d,n,a=0,typ=0,quality=1,z=0,fh=3.55):
 if quality and (quality==2 or name.startswith("05") or name.startswith("04")):return detailblock(x,y,w,d,n,a,typ,quality,z,fh)
 assert 1<=n<=30,(x,y,n)
 a=radians(a);base=lot(x,y,w,d,a);B=local(x,y,a);h=fh*n
 blocks.append((name,x,y,w,d,a,h+z,z))
 wall=[0xd4aa96,0xe1d8c6,0xc6bbb2,0xede8db,0x999691,0xbba999,0xd1cdc4][typ]
 wall=tone(wall,u(.92,1.045))
 B(0,0,z,w,d,h,wall);B(0,0,h+z,w+.56,d+.56,.32,white)
 B(0,0,z+h+.32,w-.56,d-.56,.05,pick([0x8e8b84,0x99958d,0xa9a198,0x84817c]))
 if quality:
  for t in [-1,1]:
   B(0,t*(d/2-.12),z+h+.34,w,.24,.64,trim)
   B(t*(w/2-.12),0,z+h+.34,.24,d,.64,trim)
  for l in range(max(1,int(w/22))):
   p=(l+.5)*w/max(1,int(w/22))-w*.5
   B(p,-d*.16,h+z+.36,4.6,4,2.3,wall)
   B(p,-d*.16,h+z+2.65,5.1,4.45,.2,white)
   for k in range(3):
    B(p-1.5+k*1.5,d*.21,h+z+.36,1.25,1.8,.85,0xd2cfc2)
    B(p-1.5+k*1.5,d*.21,h+z+1.2,.97,1.36,.04,steel)
  if quality>1:
   for j in range(int(w//4)):B(-w/2+2+4*j,0,h+z+.38,.05,d-.6,.026,0x666663)
 for side in [-1,1]:
  Y=side*d/2
  count=max(1,round(w/3.6));span=w/count
  for j in range(n):
   level=j*fh+z
   if quality==0:
    B(0,Y+side*.04,level+.85,w-.76,.10,fh*.52,0x51606a,1)
    continue
   B(0,Y+.045*side,level+.75,w-1,.12,fh*.63,0x454446)
   B(0,Y+side*.21,level+.19 if n==15 else level+.57,w+.25,.56,.79 if n==15 else .24,0xb59787 if n==15 else white)
   B(0,Y+side*.19,level+fh-.61,w,.42,.62 if n==15 else .14,0xb59787 if n==15 else trim)
   for i in range(count):
    l=-w*.5+(i+.5)*span
    B(l,Y+.12*side,level+.9,span*.79,.10,fh*.55,0x544e4d if n==15 else pick([glass,0x48606b,0x647780,0x314852,0x486073]),1)
    if quality>1:
     B(l,Y+.2*side,level+.87,.09,.09,fh*.57,0xacaeab)
     B(l,Y+.2*side,level+fh*.66,span*.87,.09,.085,0xb2b1ad)
     if R.random()<.34:
      B(l-.49,Y+.39*side,level+.13,.86,.44,.53,0xdbd9d1)
      B(l-.56,Y+.62*side,level+.19,.54,.047,.4,0x757671)
   if typ==0 and quality>1 and side==1:
    B(0,Y+.78,level-.02,w,1.8,.19,white)
    B(0,Y+1.56,level+.15,w,.18,.72,0xc8c2b6)
    B(0,Y+1.56,level+1.02,w,.12,.095,steel)
  if quality==0:
   for i in range(1,count):B(-w/2+i*span,Y+.12*side,z,.73,.22,h,wall)
  else:
   for i in range(count+1):
    B(-w/2+i*span,Y+side*.22,z,.34 if n==15 else (.64 if i%4 else .94),.46,h,wall if n==15 or i%4==0 else white)
   for j in range(n):
    B(side*(w/2+.04),0,z+j*fh+.82,.14,d*.24,fh*.54,glass,1)
   if z==0 and w>20 and quality>1:
    B(0,Y+2*side,3.31,7,4.2,.28,white)
    B(0,Y+side*.4,.14,5,.34,3.1,dark,1)
    for j in range(4):B(0,Y+side*(2.4-.35*j),.13*j,6,4.7-.7*j,.14,trim)
    for k in [-1,1]:B(2.7*k,Y+3.4*side,.1,.4,.4,3.3,white)
def wing(x,y,X,Y,d,n,t=0,q=1,z=0):
 block((x+X)/2,(y+Y)/2,hypot(x-X,y-Y),d,n,degrees(atan2(Y-y,X-x)),t,q,z)
def textmesh(txt,x,y,z,height,width,h,font='MaShanZheng-Regular.ttf'):
 from fontTools.ttLib import TTFont
 from fontTools.pens.basePen import BasePen
 ft=TTFont(font);gs=ft.getGlyphSet();sc=height/ft['head'].unitsPerEm
 class Pen(BasePen):
  def _moveTo(self,p):self.seq=[p]
  def _lineTo(self,p):self.seq.append(p)
  def _qCurveToOne(self,c,p):
   a=self.seq[-1]
   for t in [.25,.5,.75,1]:self.seq.append(tuple(A*(1-t)**2+2*t*(1-t)*B+t*t*C for A,B,C in zip(a,c,p)))
  def _closePath(self):
   if len(self.seq)>2:self.g=self.g.symmetric_difference(Polygon(self.seq).buffer(0))
 for i,ch in enumerate(txt):
  pen=Pen(gs);pen.g=Polygon();gs[ft.getBestCmap()[ord(ch)]].draw(pen)
  for t in constrained_delaunay_triangles(pen.g).geoms:
   tri(*[(x+(i-(len(txt)-1)*.5)*width+a*sc-height*.5,y,z+b*sc) for a,b in list(t.exterior.coords)[:3]],h,5)
def road(pts,w=10,z=.14,main=True):
 coords=[pts[0]]
 for A,B,D in zip(pts,pts[1:],pts[2:]):
  k=min(.31,10/hypot(A[0]-B[0],A[1]-B[1]),10/hypot(D[0]-B[0],D[1]-B[1]))
  for l in range(9):
   t=l/8;coords.append(tuple(b+k*((a-b)*(1-t)**2+(c-b)*t*t) for a,b,c in zip(A,B,D)))
 coords.append(pts[-1]);g=LineString(coords);paths.append((g,w));roads.append((coords,w,main))
def safe(g):
 if not g.is_empty:
  if g.geom_type=='Polygon':yield g
  else:
   for q in getattr(g,'geoms',[]):yield from safe(q)
def layer(g,z,h,m=0,d=0):
 for a in safe(g):
  if a.area>.002:poly(a,z,h,m,d)
def curbs():
 global roadspace,roads
 lotsurface=union_all(lots).buffer(.12)
 crop=lotsurface.union(lake.buffer(1.18)).union(Point(1118,1053).buffer(37.5))
 fields=[g.buffer(w/2) for g,w in paths]
 forway=union_all([a for a,(_,ww,main) in zip(fields,roads) if main]).buffer(2.52).buffer(-2.52).simplify(.044).difference(crop)
 paving=union_all(fields).buffer(2.51).buffer(-2.51).simplify(.048).difference(crop)
 roadspace=paving.buffer(2.04);prepare(roadspace)
 layer(forway,.086,0x565353,6,.09)
 layer(paving.difference(forway),.094,0xada496,7,.1)
 layer(paving.buffer(1.99).difference(paving).difference(crop),.217,0xa29c91,7,.219)
 layer(paving.buffer(.22).difference(paving).difference(crop),.24,0xc8c1b2,0,.236)
 layer(forway.buffer(-.28).difference(forway.buffer(-.379)),.091,0xe8e3d5)
 layer(forway.buffer(-.091).difference(forway.buffer(-.154)),.095,0x434344)
 # lamp standards, roadway drains, tactile paving
 for i,(g,w) in enumerate(paths):
  for dx in [-1,1]:
   for j in range(8,int(g.length)-4,23):
    p=g.interpolate(j);q=g.interpolate(j+1)
    a=atan2(q.y-p.y,q.x-p.x)
    def coord(r):return (p.x-dx*r*sin(a),p.y+dx*r*cos(a))
    x,y=coord(w/2+.73)
    if paving.contains(Point(x,y)) or crop.contains(Point(x,y)):continue
    B=local(x,y,a)
    if w>=8:
     pipe((x,y,.215),(x,y,5.7),.102,.061,0x848781)
     cyl(x,y,.21,.165,.44,0x606257,0,8)
     for m in range(5):
      angle=pi/2*m/5;angle2=pi/2*(m+1)/5
      A=coord(w/2+.73-.64*(1-cos(angle)));D=coord(w/2+.73-.64*(1-cos(angle2)))
      pipe((*A,5.7+.64*sin(angle)),(*D,5.7+.64*sin(angle2)),.058,.057,steel)
     B(0,-dx*.96,6.3,.33,.88,.14,0x454a49);B(0,-dx*1.1,6.24,.26,.51,.107,white)
    B(0,-.94*dx,.09,.72,.28,.012,0x363433)
    for k in range(9):B(.072*(k-4),-.94*dx,.103,.039,.257,.008,steel)
   if w>=10 and i>=4:
    ts=g.offset_curve(dx*(w/2+1.37)).buffer(.134).intersection(roadspace).difference(paving).difference(crop)
    layer(ts,.22,0xb9a26b)
  if w>14:
   for j in range(0,int(g.length)-4,9):
    line(g.interpolate(j).coords[0],g.interpolate(j+4).coords[0],.09,.127,.008,0xefe4cc)
 for x,y in [(1064,987),(1170,987),(1196,572),(1271,570),(1267,1058),(1045,923)]:
  for j in range(9):
   layer(rect(x-2,y-3.9+j*.96,x+2,y-3.46+j*.96).intersection(forway),.103,0xe5e1d7)
 # library forecourt
 for side in [-1,1]:
  for j in range(5):
   x=1118+side*(7.9+3.36*j)
   for y in [799,824,847]:
    box(x,y,.076,3.22,1.23,.336,0x937c65)
    box(x,y,.41,3.16,1.16,.56,0x425a29,2)
  for j in range(1):
   x=1118+side*4.45;y=797+2.58*j
   pipe((x,y,.11),(x,y,.77),.094,.088,0x3c3e3c)
   cyl(x,y,.68,.101,.045,0xd5bf81,0,8)
 roads=[(pts,w) for pts,w,main in roads]
def promenade():
 # shoreline coping, twin white lanes; break run near the outfall
 bank=lake.buffer(5.54).difference(lake.buffer(1.04))
 pier=union_all(lots).buffer(.18)
 layer(bank.difference(pier),.102,0x999789,7,.099)
 run=rect(671,740,905,1018)
 for a,b,z,c in [(1.27,3.64,.115,0x307897),(1.34,1.44,.129,0xe7e5d5),(2.35,2.45,.129,0xe7e5d5),(3.47,3.57,.129,0xe7e5d5)]:
  layer(lake.buffer(b).difference(lake.buffer(a)).intersection(run).difference(pier),z,c,6)
 for width in [1,4.89]:
  layer(lake.buffer(width+.136).difference(lake.buffer(width)),.158,0xd2c9b9,0,.148)
 for j in range(0,int(lake.exterior.length),21):
  p=lake.exterior.interpolate(j);q=lake.exterior.interpolate(j+.75);t=atan2(q.y-p.y,q.x-p.x)
  for s in [-1,1]:
   x=p.x+4.66*s*sin(t);y=p.y-4.66*s*cos(t)
   if lake.distance(Point(x,y))<4.42 or pier.distance(Point(x,y))<1:continue
   B=local(x,y,t)
   pipe((x,y,0),(x,y,3.8),.079,.052,0x646257)
   pipe((x,y,3.64),(x,y,3.93),.082,.34,0x868077,0,12)
   cyl(x,y,3.93,.36,.066,0xd1cbb7,0,16)
   B(2.52,0,.13,2.69,.7,.41,0xc4bcaa);B(2.52,0,.55,2.78,.81,.1,0xded5c6)
   if j%4==0:
    B(-2,0,.12,.126,.124,1.93,0x3a5253)
    B(-2,0,1.47,1.15,.067,.64,0x267981)
    for k in range(32):
     a=k*pi/16;b=(k+1)*pi/16
     pipe((x-2*cos(t)+.36*cos(a),y-2*sin(t),.94+.36*sin(a)),(x-2*cos(t)+.36*cos(b),y-2*sin(t),.94+.36*sin(b)),.074,.074,0xe4692a if k%8<6 else white)
 for x,y in [(912,951),(899,987),(916,906)]:
  if lake.distance(Point(x,y))<13:continue
  cyl(x,y,0,11,.081,0xada69c,7,48);ring(x,y,10.65,.77,.087,0x487e95);ring(x,y,9.13,.146,.088,white)
  for i in range(4):
   a=i*1.57;X=x+7*cos(a);Y=y+7*sin(a)
   for k in [-1,1]:pipe((X+.73*k,Y,0),(X+.73*k,Y,1.8),.078,.078,0x1d7265)
   box(X,Y,1.78,1.62,.145,.116,0xd69a39)
