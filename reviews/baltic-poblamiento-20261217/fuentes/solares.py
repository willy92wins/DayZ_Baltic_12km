from ambiente import *
# Orientación de la linde respecto a la casa, semianchos, retranqueo frontal y fondo.
PREDIO={
 'Ba1':(90,11.8,12,10.4,18.),'Ba2':(-180,12.4,12,9.3,25.),
 'Ba3':(0,12,13,12.1,21.),'Ba4':(0,16,12,10.3,20),
 'Ba5':(0,14.1,13,9.5,17),'Ba6':(-90,13.3,14,9.2,15.),
 'Ba7':(0,12.7,13,9.1,14.),'Ba8':(90,16,15,7.8,17),
 'Ba9':(90,12.6,14,8.8,18),'Ba10':(90,15,15,8.2,14.),'Ba11':(-90,16,15,10.4,22),
 'Ua1':(180,12.,13,7.5,12),'Ua2':(0,13,13.,8.,14.),'Ua3':(0,11.,10.5,8,14.1),
 'Ua4':(90,12,10.3,7.6,12.5),'Ua5':(90,9.5,9.8,8.6,11.7),
 'Ua6':(0,11,13,9.7,14),'Ua7':(-90,11.4,12.0,9.,12.6),
 'Ua8':(90,12,12,9,16.3),'Ua9':(0,12,11,8.2,12),
 'Mf1':(0,14,14,8.4,12),'Mf2':(0,16.,13.5,8.4,14)}
def predio(m,ref):
 q=m[ref];da,L,R,F,H=PREDIO[ref]
 return q.p,q.a+da,L,R,F,H
def anexos(m):
 # Edificios sueltos en los patios y las laderas. Los bajos no cierran los atajos al paseo.
 for j,(k,x,z,a)in enumerate([
 ('shed_w1',8665.7,10026.6,128.),('garage_small',8680.4,10043.,140.),
 ('shed_m1',8697.,10048.,-45.),('shed_m3',8692.,10048.,-36.),
 ('shed_m1',8701.,10073.7,-74.),('garage_small',8772.,10030.7,-105.),
 ('shed_w1',8774.,10046.5,75.),('shed_m2',8777.7,10058.,168.),
 ('shed_m3',8722.,10115.,7.),('shed_w3',8721.,10136.,-11.),
 ('shed_w6',8681.,10140.1,122.),('garage_small',8689.,10171.3,27.),
 ('shed_w2',8734.,10148.,64.),('shed_m1',8814.4,10063.2,88.),
 ('shed_w6',5597.1,8079.,57),('misc_hutch',5562.,8067.,38.),
 ('shed_open_sideroof',5553.,8086.,14.),('misc_polytunnel',5628.,8109.,-130.),
 ('misc_greenhouse',5653.,8115.,42.),('misc_hutch',5668.,8128.,30.),
 ('misc_polytunnel',5747.,8142.,17.),('shed_w1',5705.,8134.,-73.),
 ('shed_w6',5801.5,8137.,-17.),('misc_greenhouse',5829.,8144.,-3.),
 ('shed_w6',3125.3,8556.,-50.),('shed_w4',3121.6,8563.,-75.),
 ('shed_m1',3034.,8539.,25.),('shed_m2',3023.,8532.9,14.),
 ('shed_w3',3067.,8622.,10.),('misc_greenhouse',3125.,8609.,19.),
 ('shed_m1',3092.7,8542.3,-124.),('shed_m4',3004.8,8587.1,206.),
 ('shed_m1',3206.2,8756.,-69.),('power_transformer_build',3157.,8750.,81.)]):
  code='M'if j<14 else 'B'if j<24 else 'U'if j<32 else 'P'
  m.colocar(code+'-ed'+str(j),k,x,z,a,'anexo',radio=3.85,paso=1.)
 # Partiendo de la distribución de cada casa, orientar puertas laterales al centro del solar.
 for ref,k,dir,depth in [
 ('Ba1','shed_w1',1,12),('Ba1','misc_chickencoop',-1,12),
 ('Ba2','shed_w2',1,13),('Ba2','misc_greenhouse',-1,16),('Ba2','misc_chickencoop',1,19),
 ('Ba3','shed_w3',1,14),('Ba3','misc_chickencoop',-1,5),
 ('Ba4','misc_chickencoop',1,8),('Ba5','shed_w2',1,10),('Ba5','misc_greenhouse',-1,12),
 ('Ba6','shed_w3',-1,10),('Ba7','misc_chickencoop',-1,8),('Ba7','shed_w1',1,9),
 ('Ba8','shed_w1',1,11),('Ba9','shed_w3',1,12),('Ba9','misc_chickencoop',-1,11),
 ('Ba10','shed_w2',1,8),('Ba10','misc_hutch',-1,8),('Ba11','shed_w6',-1,10),
 ('Ba11','misc_chickencoop',1,7),
 ('Ua1','shed_w3',1,6),('Ua2','shed_m1',-1,10),('Ua3','shed_w2',1,9),
 ('Ua4','shed_w1',-1,8),('Ua6','shed_w1',1,8),
 ('Ua7','shed_m3',1,8),('Ua8','shed_w1',1,11),('Ua9','shed_m4',1,6)]:
  p,a,L,R,F,H=predio(m,ref);idx=ref+'_'+k
  w,d=talla(k);W=R if dir==1 else L
  def op():
   for side in [dir,-dir]:
    for v in [depth,depth-2,depth+2,depth-5.,depth+3.45]:
     for shift in [0,-2.,1.4,-5.]:
      t=max(0.,W-1.6-max(w,d)/2.+shift)
      X,Z=marco(p,a,side*t,v)
      yield X,Z,a+(90 if k=='shed_w2'else -90 if k=='shed_m3'else 0)+(2.4 if side==1 else -3.1)
  m.opciones(idx,k,op(),'anexo')
def hogares(m):
 # Un área de trabajo por casa. Leña a lo largo del hastial, arbustos y perreras en las esquinas.
 for j,ref in enumerate(PREDIO):
  p,a,L,R,F,H=predio(m,ref);q=m[ref]
  side=(1 if j in [2,3,7,9,11,14,17,18,19]else -1)
  u=q.huella
  def colocar(ix,k,opts,av=False,mar=.35,aire=.29):
   return m.opciones(ref+'-'+ix,'misc_'+k,((*marco(p,a,x,z),a+b)for x,z,b in opts),avisa=av,mar=mar,aire=aire)
  an=np.max(np.abs((sh.get_coordinates(u)-p)@ejes(a).T),axis=0)
  if j not in (5,10,12,15,18,19):
   k='woodreserve'if j in (0,3,6,9,16)else 'woodpile1'
   le=colocar('le',k,[(s*(an[0]+.9),z,-1.7*s)for s in (side,-side)for z in [1.1,-.8,2.4,-2]]+[(2.,an[1]+1.4,88.)])
   if le:
    x,z=(le.p-p)@ejes(a).T
    colocar('to','woodblock',[(x+dx,z+dz,34)for dx in [np.sign(x),-.8*np.sign(x)]for dz in [1.62,-1.7,-2.36]])
  if j in [1,3,6,8,10,13,16,18]:
   colocar('pe','doghouse',[(s*e,z,15*s)for s in [-side,side]for e in [R-2.2,L-1.9,an[0]+1.1]for z in [-F+2.,1.7,4.7]])
  if j in [0,2,4,5,7,10,11,14,15,18,20]:
   colocar('wc','toilet_dry',[(s*e,z,rot)for s in [side,-side]for e in [L-2,R-2,L-4.,R-4.,1.6]for z,rot in [(H-2,3),(H-4.,7),(5.,-s*83)]])
  if j in [0,2,4,8,10,12,15,16,17,19]:
   colocar('ba','bench3',[(x,-an[1]-1.15,180)for x in [an[0]-.9,2.-an[0],0]]+[(side*(an[0]+1.3),0.,-side*90.)])
  if j in [1,3,6,8,12,13,17]:
   colocar('bu','postbox1',[(s*x,-F,z)for s in [-side,side]for x in [3.3,4.,5.3]for z in [180]])
 for j,(k,x,z,a) in enumerate([('woodpile1',5562.4,8082.,18.),('woodpile1',5562.9,8080.,19.),('woodblock',5561.1,8080.,27),('tirepile',5558.4,8081.,36.),('pallet',5696.,8132.,9.),('toilet_dry',5691.,8136.,3.),('bench3',5735.,8117.,197.),('tirepile',5817.,8110.,142.)]):
  m.marca('B-po'+str(j),k,x,z,a,r=2.)
def barrios():
 m=inicial()
 anexos(m);hogares(m)
 return m
if __name__=='__main__':
 m=barrios();reporte(m)
 for j in 'MBUP':dibujo(j,m.lista(),3.5,ref='patio')
