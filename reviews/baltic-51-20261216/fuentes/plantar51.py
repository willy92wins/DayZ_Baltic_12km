from artesano import *
def brotes(h,p,pts,seed,amp=.62):
 # Conservar manchas de hierba seca dejando tramos de grava al descubierto.
 # La banda completa termina a ambos lados en alfa vacío. Un recorte en U
 # se apreciaba a contraluz como una línea vertical, sobre todo en el 113.
 rng=np.random.default_rng(seed+4705)
 arroyo=seed==16830419
 n=0
 for x,y,z in pts:
  if len(h.points)>24485:break
  prob=1.
  if rng.random()>prob:continue
  if not arroyo and (np.hypot(x-11451.2,z-6818.8)<2.06 or np.hypot(x-11426.9,z-6802.8)<1.9):continue
  a=rng.uniform(0,6.28)
  r=rng.uniform(.193,.341) if arroyo else rng.uniform(.22,.401)
  for j in range(3):
   angle=a+j*1.047+rng.uniform(-.24,.24)
   right=np.array([np.cos(angle),0,np.sin(angle)])
   d=right*r*rng.uniform(.47,.80)
   perp=np.cross([0,1,0],right)
   lean=perp*r*rng.uniform(-.24,.24)
   at=np.array([x,y-.117,z])-p+lean*.52
   alto=np.array([0,(r+.108)*rng.uniform(.83,1.12),0])+lean
   offset=vertices(h,[at-.65*d,at+.65*d,at+alto-d,at+alto+d])
   uv=[(.002,.395),(.998,.395),(.002,.002),(.998,.002)]
   for ix in [(0,1,2),(1,3,2)]:
    for side in (-1,1):
     v=.8*side*perp+[0,-.6,0]
     face3(h,offset,ix if side==1 else ix[::-1],tuple(v),rush,uv)
  n+=1
 return n
