"""Encuadres a altura del personaje. Solo visita visual, sin cambios de control, tráfico ni IA."""
from pasos20 import *
from fronda20 import ocupar
from sembrar20 import PLAN6
from puestos20 import DIEZ
def oficios():
 # Cámara y blanco, en el sistema local de cada objeto. El eje -Z da al visitante.
 cuadro=[
 ('El pez de vidrio de Bolshaya Vruda',(-4.37,-7.41),(0.,-.25,1.32)),
 ('El último periódico de Moskovski',(1.40,-5.70),(.12,-.32,1.48)),
 ('La báscula del lago de Gdov',(-1.07,-2.16),(.0,-.12,.66)),
 ('El hospital de boyas de Ust-Luga',(3.76,-3.17),(.4,-.17,1.04)),
 ('El turno de noche de Mgá',(-2.39,-5.37),(-.32,-.22,1.23)),
 ('El cine de verano en Begunitsy',(1.16,-3.61),(.01,-.11,1.31)),
 ('Los buzones de Sestroretsk',(1.68,-3.78),(0.,0.,1.02)),
 ('El semáforo de Narva-Jõesuu',(-2.55,-6.61),(-.06,.02,2.52)),
 ('Los vestidores de Sillamäe',(-3.89,-6.11),(-.14,-.38,1.12)),
 ('La última recogida en Tosno',(-.78,-3.11),(.73,0.,.66)),
 ('Las golondrinas de Gátchina',(4.37,-5.34),(.24,.22,.59)),
 ('El cambio de turno en Slantsy',(.49,-4.82),(-.18,-.21,1.26)),
 ('La libreta del humedal de Mshinskoye',(-.21,-2.47),(-.16,-.17,.92)),
 ('Los resineros de Liubochazhie',(.92,-2.38),(.29,-.23,.56)),
 ('El lavadero del Saba',(-1.92,-3.13),(.03,.06,.75)),
 ('El restaurador de Nóvgorod',(2.11,-3.89),(.0,-.15,1.28))]
 sitios=PLAN6+[(l,0.,0.,0.)for l in DIEZ.values()]
 for (l,x,z,g),(t,u,b)in zip(sitios,cuadro,strict=True):
  a=giro(g);v=np.array([x,z])
  yield l,t,tuple(u@a+v),(*tuple(b[:2]@a+v),b[2]),1.26
def miradores():
 return [
 (K,'La aduana y las vallas antes del puente',(-3.76,-38.22),(-1.9,-12.1,2.38),1.2),
 (K,'Los dos pasos del control',(1.16,-21.24),(-1.29,-10.78,1.53),1.2),
 (K,'Puente de piedra y barranco desde la ribera',(-15.65,-.92),(1.3,-.48,-.4),1.2),
 (K,'Frente del portón desde el puente',(-1.04,-7.12),(.21,13.43,5.25),1.2),
 (K,'Desde el patio hacia las torres',(-.55,33.96),(0.,13.55,5.41),1.5),
 (A,'El apeadero desde la vía',(10.15,-15.86),(.34,-2.16,1.46),1.35),
 (A,'La rampa del andén y la marquesina',(-12.38,-5.47),(-1.13,-4.41,1.25),1.35),
 (V,'El porche de la isba',(3.86,-14.82),(-1.26,-1.62,2.),1.56),
 (V,'La casa de baños desde la leñera',(-4.58,-3.85),(-11.56,2.52,1.27),1.56),
 (M,'Edificio de señales de Mgá',(.12,-13.75),(0.,-5.85,3.54),1.1),
 (M,'El control de circulación y las dos vías',(-19.64,29.3),(0.,4.7,6.5),1.05),
 (M,'La salida de Mgá hacia las vías',(9.78,10.36),(8.07,5.62,1.02),1.),
 (M,'El cuadro de circulación de Baltic',(-6.34,4.64),(-14.82,-1.84,6.48),7.06),
 (G,'El patio del ahumadero',(10.58,-2.14),(1.,-1.42,1.57),1.25),
 (G,'Del secadero a la entrada',(4.92,-7.95),(-1.5,-2.79,1.67),1.25),
 (G,'Los pescados en el interior',(2.29,-2.78),(-.82,.91,2.03),1.1),
 (S,'En la playa del Ládoga, frente al varadero',(3.41,-18.51),(.31,-5.67,1.3),1.04),
 (S,'Nave de carpintería y acopio de tablones',(-9.5,12.41),(1.24,2.67,1.85),1.18),
 (S,'La barca sobre los caballetes y la ventana al lago',(-.95,5.63),(.7,-2.92,1.06),1.06),
 (OES,'Narva y la entrada desde el puente',(-14.53,-20.49),(-.47,-8.1,2.71),1.4),
 (OES,'El portón de la aduana',(-1.37,-9.21),(.03,.24,3.37),1.2),
 (OES,'La mesa de rodillos y el equipaje',(-1.16,-15.58),(-3.17,-11.91,1.19),1.2),
 (EST,'La oficina y la torre de Ivangórod',(-4.2,-19.76),(4.13,.51,4.9),1.25),
 (EST,'Control de pasaportes, puesto 02',(-.754,-2.16),(-3.68,1.49,1.77),1.35),
 (EST,'El patio del carro de equipajes',(-9.742,5.67),(-5.21,1.42,1.45),1.25),
 (OES,'La salida hacia Ivangórod con el control a un lado',(-10.976,13.317),(-10.34,-10.28,1.93),1.3),
 (EST,'Regreso al puente por el acceso de la torre',(19.471,-10.51),(6.627,-.063,3.62),1.3)]+list(oficios())
@lru_cache(None)
def verde(l):
 puntos=[];huecos=[]
 mods={q['id']:q['matrix']for q in read(DIR/'seleccion.json')['cambios']}
 for r in vecinos(l.reg,340 if l.reg=='K'else 140):
  if r['model']not in GR:continue
  t=r.copy()
  if t['ids']in mods:t['matrix']=mods[t['ids']]
  if np.linalg.norm(raiz(t)[::2]-l.p)>l.r+7:continue
  o=ocupar(t);puntos.append(o['vista'] if o['tipo'] not in ('frondosa','conifera')else o['geo'])
  huecos.append(o['id'])
 return sh.STRtree(puntos),huecos
def medir(l,u,lim,estricto=False):
 ge,nm,via,nv=obra(l);z=suelo_final();xy=l.w(u)
 ang=np.arange(0,np.pi*2,.24)
 test=np.vstack([u,u+.27*np.c_[np.sin(ang),np.cos(ang)]])
 g=cot(l.w(test),z);y=g.copy()
 if len(via):
  ok=via[:,:,2].max(1)<lim
  if np.any(ok):y=np.maximum(g,pkc.pisada(via[ok],test)+l.y)
 m,o=pkc.vecino(ge,nm,test[:1],y[:1]-l.y,1.52)
 v,idx=verde(l);pt=sh.Point(xy);j=v.nearest(pt)
 d=v.geometries[j].distance(pt) if j is not None else 1000.
 return dict(ground=g[0],local=u,support=y[0]-g[0],suelo=y[0],geo=m[0],edificio=o[0],vegetacion=d,clear=min(m[0],d),desnivel=np.ptp(y))
def tomas(src,sel=None,strict=True):
 assert src==DIR
 filas=[];apoyos=[]
 for i,(l,t,u,b,lim)in enumerate(miradores(),1):
  k='V%02d'%i
  if sel and k not in sel:continue
  c=medir(l,np.array(u),lim)
  q=l.w(u);p=l.w(b[:2]);pos=[q[0],c['suelo'],q[1]];obj=[p[0],l.y+b[2],p[1]]
  print(k,l.n,'g,apoyo,geo,verde,pend.',np.array([c[n]for n in ('ground','support','geo','vegetacion','desnivel')]).round(3).tolist(),c['edificio'],flush=True)
  if strict:assert c['ground']>1.36 and c['desnivel']<.148 and c['clear']>.387 and 0<=c['support']<9.,k
  filas.append((k,t,pos,obj));apoyos.append(dict(c,id=k,sector=l.n))
 assert not sel or len(filas)==len(sel)
 return filas,apoyos
if __name__=='__main__':tomas(DIR,strict=False)
