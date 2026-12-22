# End panels are baked into the polished baseline. Remove each entire old
# 12-triangle primitive before adding real frames, reveals and separate lights.
def refit(key,targets):
 path=ROOT/f'{key}.npz'
 with np.load(path) as data:v,f,c=[data[a] for a in 'vfc']
 corners=v[f].astype(float)*[1.08,-1.08,1]+[1118,923,0]
 pts=corners.mean(axis=1)
 remove=np.zeros(len(f),dtype=bool)
 begin(parts[key][0])
 for x,y,sign in targets:
  _,_,_,width,depth,a,height,_=next(r for r in w['blocks'] if r[1:3]==[x,y])
  dx=pts[:,0]-x;dy=pts[:,1]-y
  u0=(dx*cos(a)+dy*sin(a))*sign-width*.5
  t0=-dx*sin(a)+dy*cos(a)
  mask=(abs(u0)<.14)&(abs(t0)<depth*.125)&np.all(c==[50,83,105,1],axis=1)
  floors=round(height/3.55)
  assert mask.sum()==floors*12,(x,y,mask.sum())
  remove|=mask
  B=local(x,y,a)
  def J(t,o,z,l,d,h,col,m=0):B(sign*(width/2+o),t,z,d,l,h,col,m)
  warm=0xb3a592 if key==10 else 0xaba99f
  J(0,.034,.16,depth-.1,.084,.62,0x867e71)
  for e in (-1,1):
   J(e*2.84,.07,.8,.26,.16,height-.82,warm)
   J(e*(depth/2-.73),.09,.32,.135,.2,height-.3,0x8f908b,5)
  for j in range(floors):
   level=j*3.55
   J(0,.05,level+3.21,depth-.14,.14,.112,0xaaa396)
   J(0,.09,level+3.32,5.92,.24,.098,0xc5baaa)
   # 121 already provides a left sash at -1.3 on the two western ends.
   for mid in [-1.3,1.3]:
    z=level+1.17
    if key==9 or mid>0:
     J(mid,.065,z,1.74,.164,1.47,0x343f43)
     for k in range(3):
      J(mid+(k-1)*.535,.162,z+.048,.51,.066,1.37,[0x48565b,0x677172,0x515d5c][(j+k)%3],1)
     for t in [-.267,.267]:J(mid+t,.205,z,.075,.065,1.46,0xbeb9ac,5)
    for t in [-.867,.867]:J(mid+t,.11,z-.04,.112,.26,1.59,0x877f73)
    J(mid,.214,z+.995,1.74,.106,.084,0xd0cabc,5)
    J(mid,.13,z+1.47,1.95,.35,.128,0xc4baaa)
    if key==9 or mid>0:J(mid,.176,z-.11,2.02,.48,.115,0x9f9586)
    if key==10 and mid<0:J(mid,.19,z-.19,2.02,.5,.118,0x9f9586)
   J(0,.055,level+.29,4.76,.13,.59,0xb7aea1 if key==10 else 0xb3b3ab)
   for t in [-.17,.17]:J(t,.084,level+.88,.12,.2,2.32,warm)
   if key==10:
    for k in range(5):J(4.64,.119,level+1.34+k*.124,.82,.25,.071,0x848179,5)
  J(0,.15,height-.31,depth+.22,.48,.162,0x908e83)
 new=np.array(V,'f4');new[:,:2]-=[1118,923];new*=np.array([S,-S,1])
 ids,ix=np.unique(f[~remove].flatten(),return_inverse=True)
 faces=np.vstack((ix.reshape(-1,3),np.array(F)[:,::-1]+len(ids))).astype('i4')
 np.savez(path,v=np.vstack((v[ids],new)),f=faces,c=np.vstack((c[~remove],np.array(C,'u1'))))
 parts[key]=[parts[key][0],key,len(faces)]
 print('end panels replaced',key,remove.sum()//12)
refit(9,[(1356,305,1),(1356,305,-1)])
refit(10,[(525,894,-1),(504,855,-1)])

# Lake approach. Use the existing centre stair sash; articulate its wide returns.
def lake_returns():
 key=7
 path=ROOT/'7.npz'
 with np.load(path) as data:v0,f0,c0=[data[n] for n in 'vfc']
 begin(parts[key][0])
 B=local(953,698,pi/4)
 for side in [-1,1]:
  for e in [-1,1]:
   B(16.59*side,14.9*e,.17,.16,.18,17.48,0x88857f,5)
   B(16.58*side,3.1*e,.18,.21,.37,17.57,0xb4aba1)
  for floor in range(5):
   z=3.55*floor
   B(16.57*side,0,z+3.17,.18,34.94,.107,0xb7afa6)
   for y in [-11.14,-6.88,6.88,11.14]:
    B(16.59*side,y,z+1.12,.17,2.39,1.67,0x485258,1)
    for offset in [-1.2,-.41,.41,1.2]:B(16.704*side,y+offset,z+1.12,.105,.084,1.69,0xb0afa8)
    B(16.71*side,y,z+2.35,.092,2.42,.074,0xbbb4ab)
    B(16.68*side,y,z+1.03,.46,2.63,.112,0x908778)
    B(16.63*side,y,z+2.8,.33,2.63,.096,0xa69c91)
 new=np.array(V,'f4');new[:,:2]-=[1118,923];new*=np.array([S,-S,1])
 f=np.vstack((f0,np.array(F)[:,::-1]+len(v0))).astype('i4')
 np.savez(path,v=np.vstack((v0,new)),f=f,c=np.vstack((c0,np.array(C,'u1'))))
 parts[key]=[parts[key][0],key,len(f)]
lake_returns()
