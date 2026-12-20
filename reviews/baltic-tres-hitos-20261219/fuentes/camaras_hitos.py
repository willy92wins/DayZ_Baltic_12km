"""Vistas de los tres edificios sobre el WRP integrado. Sólo puntos con apoyo medido."""
from accesos_hitos import *
# X Z absolutos en la calle. X Z cota relativos al modelo en interiores y destinos.
ELEGIDAS=[
 ('B01','La Casa de la Cultura desde la parada',(5717.5,8104.6),(-2.2,-11.6,4.35)),
 ('B01','Hacia la rampa por la plaza',(5705.2,8114.1),(-6.3,-13.1,2.1)),
 ('B01','El patio de butacas',(0.,-4.4,.72),(.25,8.52,3.10)),
 ('B01','Acceso por el ala este',(5739.4,8122.8),(15.56,-4.75,2.34)),
 ('B01','La fachada del patio',(5702.8,8153.1),(-1.5,13.28,3.14)),
 ('U01','Llegada por la orilla de Ust-Luga',(3039.5,8621.62),(4.6,-7.42,12.8)),
 ('U01','La entrada junto al mar',(3041.55,8614.05),(-6.44,-7.31,2.66)),
 ('U01','Centro de tráfico marítimo',(-16.735,-1.47,10.88),(-17.55,-6.1,12.12)),
 ('U01','En el puente de guardia',(1.71,-8.96,21.44),(5.12,-10.72,22.72)),
 ('U01','La torre desde las barcas',(3006.55,8605.85),(5,-8,10.26)),
 ('U01','El paso del lado este',(3057,8602.2),(-22.45,.01,2.6)),
 ('U01','La fachada de servicio',(3049.35,8588.1),(3.8,7.38,4.14)),
 ('U02','El aserradero desde el patio',(3169.4,8792.16),(-1.2,-6.22,7.64)),
 ('U02','La dársena de carga',(3169.9,8821.7),(.2,-8.9,5.25)),
 ('U02','El acceso sur y la curva de los camiones',(3149.64,8793.7),(-14.91,.16,2.16)),
 ('U02','Los cuadros de mando',(-4.88,-2.24,7.55),(1.56,-4.68,8.87)),
 ('U02','En la cabina de la torre',(-6.19,1.015,13.88),(-8.553,3.988,15.10)),
 ('U02','El regreso por el lindero',(3155.94,8831.94),(13.14,-1.5,3.4))]
REPETIR={19:'V58',20:'V53',23:'V59'}
EXTRA=[
 ('B01','La plaza desde la bomba',(5702.2,8107.6),None),
 ('U01','Desde la bajada al golfo',(3052.,8591.),None),
 ('U01','La torre desde la linde del barrio',(3074.26,8622.50),(4.6,-5.7,18.05)),
 ('U01','La torre desde el camino de playa',(3055.74,8614.62),(4.6,-5.7,17.55)),
 ('U02','Al otro lado de la madera',(3178.55,8795.),None),
 ('U02','La terraza y la puerta trasera',(3132.64,8806.45),(1.5,6.42,1.94))]
def proyecta(t,m):
 x,z=proyectar(np.array(t[:2]),m)
 return np.array([x,m[10]+t[2],z]).round(7)
def tomas(src,sel=None,strict=True):
 w=cargar(src);items=read(src/'seleccion.json')['cambios']
 points=[];aux=[]
 for k in IDS:
  v=actual(k,w,items);m=v[k]['m']
  o=native(prototipo(k).read_bytes());l=nearlod(o,3e15);p=pts(l)
  tri=p[np.array(list(caras(l)),int)]
  b=bloques(o)
  for i,(lugar,titulo,base,dest) in enumerate(ELEGIDAS+EXTRA,1):
   n='V%02d'%i
   if lugar!=k or (sel and n not in sel) or (not sel and i>len(ELEGIDAS)):continue
   elevado=len(base)==3
   uv=np.asarray(base[:2])
   xy=proyectar(uv,m)if elevado else uv
   g=float(coords(w.h,xy))
   support=0;y=g
   if dest is None:
    vieja=read(E/'solares.json')[REPETIR[i]]
    assert vieja['zona']==k and np.max(abs(xy-np.array(vieja['pies'])[::2]))<.00001
    target=np.asarray(vieja['foco'])
   else:target=proyecta(dest,m)
   r=sh.Point(xy)
   a,u=min((r.distance(z['geo']),s)for s,z in v.items()if z['tipo']!='calle' and s!=k and not z['geo'].is_empty)
   vis,t=min((r.distance(z['vis']),s)for s,z in v.items()if z['tipo']!='calle' and s!=k and not z['vis'].is_empty)
   if elevado:
    support=NEW[k]
    floor=tri[(abs(tri[:,:,2]-base[2])<.009).all(1)]
    ang=np.arange(0,np.pi*2,.24)
    test=np.vstack([uv,uv+.28*np.c_[np.sin(ang),np.cos(ang)]])
    nivel_elegido=nivel(test,floor)
    assert np.max(abs(nivel_elegido-base[2]))<.01
    y=float(m[10]+nivel_elegido[0])
    d=min(f.distance(sh.Point(uv)) for f,y0,y1,_ in b if y1>base[2]+.16 and y0<base[2]+1.92)
   else:d=r.distance(v[k]['vis'])
   proximo=min(d,a,vis)
   feet=np.array([xy[0],y,xy[1]]).round(7)
   q=sh.LineString([xy,target[::2]])
   oculto=[(s,round(r.distance(z['vis']),2))for s,z in v.items()if z['tipo']!='calle'and s!=k and z['max']>g+1.23 and q.intersects(z['vis'])]
   print(n,feet.round(2),round(d,2),u,round(a,2),t,round(vis,2),oculto[:7],flush=True)
   if strict:assert proximo>.412 and g>1.3 and g<10 and y>=g-.02 and y<g+25.5,(n,g,y,proximo)
   points.append((n,titulo,feet.tolist(),target.tolist()))
   aux.append(dict(id=n,sector=k,ground=g,clear=proximo,support=support,local=base,other=oculto))
 assert len(points)==len(sel or ELEGIDAS)
 return points,aux
if __name__=='__main__':tomas(Z/sys.argv[1],strict=False)
