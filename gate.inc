# Jiaoda Rd 99. Front and reveals from 01/02/03 and additional west_gate streetviews.
ang=-.528;cs=cos(ang);sn=sin(ang);x0=482;y0=905
def uv(x,y):return cs*(x-x0)+sn*(y-y0),-sn*(x-x0)+cs*(y-y0)
def at(x,y,z=0):return x0+cs*x-sn*y,y0+sn*x+cs*y,z
def wp(x,y,z):
 a,b=uv(x,y);return (abs(a-9)<18)&(abs(b)<10)&(z<4.1)

parts[41][0]='20 · 北园与南园 / 住宅屋面、雨篷与车棚'
w['trees']=[t for t in w['trees'] if not (-75<uv(*t[:2])[0]<19 and abs(uv(*t[:2])[1])<159)]
begin('45 · 西门 / 交大路双翼门墙与沿街收口')
H=local(x0,y0,ang)
def rod(a,b,r,c=steel):pipe(at(*a),at(*b),r,r,c,5,8)
for s in [-1,1]:
 # outer boundary, brick piers, metal panels and small street-facing units
 for i in range(42):
  d=s*(9+i*3.55)
  if abs(d)<66 or 90<=abs(d)<126:continue
  H(0,d,.03,.56,3.56,.69,0x9e9386);H(0,d,.72,.64,3.56,.128,0xc8c1ad)
  H(0,d-1.72*s,.12,.83,.77,2.45,0xb6aa95);H(0,d-1.72*s,2.57,.98,.96,.16,trim)
  for j in [1.01,2.036,2.24]:H(0,d,j,.084,3.56,.075,0x36413c)
  for j in range(17):H(0,d+(j-8)*.195,.82,.045,.044,1.56,0x35423b)
 for start,n in [(14,8),(93,5)]:
  for i in range(n):
   v=s*(start+3.23+i*6.46)
   band=pick([0x41524e,0x63453b,0x814638,0x425465,0x486054])
   if start==14 and i<(3 if s>0 else 2):continue
   H(3.09,v,.03,6.15,6.43,3.91,0xc6b9a5)
   H(3.08,v,3.94,6.68,6.48,.24,0xb7a996);H(3.09,v,4.18,6.06,6.43,.09,0x81796e)
   H(-.15,v,.32,.44,5.92,2.68,0x2a4147,1)
   H(-.359,v,2.8,.27,6.37,.964,band)
   for j in range(6):H(-.41,v+(j-2.5)*1.13,.19,.093,.079,2.66,0x948d81,5)
   H(-.89,v,2.72,1.53,6.39,.11,0xb5a58d)
   H(5.89,v,4.21,.22,6.46,.34,white)
   if i%3:H(3.46,v+.7,4.29,1.19,1.57,.67,trim);H(3.46,v+.7,4.96,1.21,1.62,.085,steel)
 H(-5.84,93.19*s,.1,11.36,119.62,.18,0xa29989,7)
 H(-11.47,93.19*s,.28,.26,119.62,.08,0xc4c1b7)
 for i in range(10,53):H(-5.84,(8+i*2.7)*s,.28,11.25,.042,.013,0x898070)
 for i in range(15):
  d=s*(12.6+i*9.65)
  if i>=3:H(-4.23,d,.28,2.18,2.21,.09,0x6e6c54)
  addtree(*at(-4.23,d)[:2],u(6.66,10.88),pick([0,1,4]))
  if i>=3:x=at(-4.23,d)[:2];ring(*x,.884,.13,.389,0xa29f91)
 for i in range(13):
  d=s*(12.6+i*10.38)
  addtree(*at(-41,d)[:2],u(9,14),pick([1,2,3]))
 for i in range(9):
  d=s*(12.6+i*14.1)
  if i%2==0:
   for j in range(3):bush(*at(-39,d+j*1.66)[:2],2,15)
 for i in range(9):
  d=14+i*3.45
  if builtC.distance(Point(at(d,s*6.73)[:2]))>1.55:addtree(*at(d,s*6.73)[:2],u(5,8),pick([0,4]))
for s in [-1,1]:
 for j in range(12):
  d=s*(9.34+2.41*j)
  for k in range(2):bush(*at(7.61+k,d)[:2],1.56,pick([15,16]))
for y in [-28,25]:
 for j in range(15):
  xo=-31.4+j*1.39
  if roadspace.contains(Polygon([at(xo+dx,y+dy)[:2] for dx,dy in [(-.34,-2),(.34,-2),(.34,2),(-.34,2)]])):H(xo,y,.106,.68,4,.018,white)
# opposite sidewalk, boundary planting, paving
# Pull the opposite kerb back at the crossing to expose the actual carriageway.
poly(Polygon([at(x,y)[:2] for x,y in [(-40,-139.5),(-32,-139.5),(-32,-21),(-38.24,-12.12),(-38.24,-2.4),(-32,7),(-32,139.5),(-40,139.5)]]),.217,0xa0988b,7,.197)
for i in range(63):
 if not -21.5<-139+i*4.46<7.32:H(-35.91,-139+i*4.46,.22,7.78,.052,.013,0x827a6e)

w['trees']=[t for t in w['trees'] if not (430<t[0]<510 and 875<t[1]<960)]
exec(file('west_real.inc'))
rewrite(119)
