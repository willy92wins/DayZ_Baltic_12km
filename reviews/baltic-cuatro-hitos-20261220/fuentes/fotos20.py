"""Encuadres a altura del personaje. Solo visita visual, sin cambios de control, tráfico ni IA."""
from pasos20 import *
from fronda20 import ocupar
def miradores():
 return [
 (K,'La aduana y las vallas antes del puente',(-3.76,-38.22),(-1.9,-12.1,2.38),1.2),
 (K,'Los dos pasos del control',(1.16,-21.24),(-1.29,-10.78,1.53),1.2),
 (K,'Puente de piedra y barranco desde la ribera',(21.85,-6.27),(-.32,.08,-.08),1.2),
 (K,'Frente del portón desde el puente',(-.48,-.3),(.91,13.43,3.54),1.2),
 (K,'Desde el patio hacia las torres',(3.53,28.96),(.29,13.74,2.64),1.5),
 (A,'El apeadero desde la vía',(10.15,-15.86),(.34,-2.16,1.46),1.35),
 (A,'La rampa del andén y la marquesina',(-12.38,-5.47),(-1.13,-4.41,1.25),1.35),
 (V,'El porche de la isba',(1.3,-13.02),(-1.26,-1.62,1.59),1.56),
 (V,'La casa de baños desde la leñera',(-4.58,-3.85),(-11.56,2.52,1.27),1.56),
 (M,'Edificio de señales de Mgá',(12.45,-26.44),(-1.17,-1.35,4.07),1.1),
 (M,'El control de circulación y las dos vías',(23.04,23.28),(1.6,4.45,3.72),1.05),
 (M,'La salida de Mgá hacia las vías',(9.78,10.36),(8.07,5.62,1.02),1.),
 (M,'Desde el nivel de los operadores',(6.56,4.36),(-5.85,4.93,8.18),7.06),
 (G,'El patio del ahumadero',(10.47,-3.22),(.77,-.94,1.42),1.25),
 (G,'Del secadero a la entrada',(4.92,-7.95),(-1.5,-2.79,1.67),1.25),
 (G,'Los pescados en el interior',(2.29,-2.78),(-.82,.91,2.03),1.1),
 (S,'En la playa del Ládoga, frente al varadero',(-6.19,-18.54),(.61,-5.89,1.63),1.04),
 (S,'Nave de carpintería y acopio de tablones',(-8.43,13.91),(1.26,3.29,1.62),1.18),
 (S,'La barca sobre los caballetes y la ventana al lago',(-.95,5.63),(.7,-2.92,1.06),1.06)]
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
