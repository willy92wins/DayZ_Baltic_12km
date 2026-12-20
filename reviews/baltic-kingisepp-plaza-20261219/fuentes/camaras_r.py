"""Dieciséis encuadres de obra y comparaciones en primera persona. Sin marcha ni IA."""
import plaza as pk
from camaras_k import *
from camaras_k import miradores as previos
ENLACES={1:1,5:8,6:9,7:10,9:12,10:13,12:18,13:19}
def miradores():
 a,b=KM
 pr=previos()
 return [pr[0],
 (a,'Frutas de temporada y pizarra',(-7.348,-11.796),(-3.798,-6.531,1.429)),
 (a,'Reparto en la esquina',(-14.954,-9.376),(-12.981,-5.241,1.161)),
 (a,'Acera del mercado y bicicleta',(8.654,-8.836),(9.615,-6.773,.709)),
 pr[7],pr[8],pr[9],
 (a,'El horario, el refugio y el quiosco',(4.81,-17.575),(8.52,-19.83,1.384)),
 pr[11],pr[12],
 (b,'Carretilla junto a la vía',(15.24,-7.496),(8.832,-4.858,.814)),
 pr[17],pr[18],
 (b,'Entrega de mercancías y escalera',(2.785,12.986),(7.157,6.598,.098)),
 (b,'Traviesas acopiadas y rampa sur',(-23.53,-6.714),(-15.45,-3.249,-.235)),
 (b,'Desde los talleres, curva de entrada',(14.951,13.332),(5.698,6.792,.534)),
 (a,'El muro detrás de la parada',(29.78,-24.39),(37.519,-32.57,1.156))]
def tomas(src,sel=None,strict=True):
 obra=src
 v=read(src/'obra.json')
 assert read(obra/'recorridos.json')['geometria']==read(obra/'paseo.json')['geometria']==v['geometria']
 assert code(terreno().tobytes())==pk.A['terreno']['alturas']and v['mundo']==pk.A['mundo']
 d,w=pistas(obra)
 for n,t in np.load(DAT/'rail.npz').items():
  if n.endswith('_paso'):w[n]=t
  if n.endswith('_geo'):d[n]=t
 planos=[(o['ref'],sh.from_wkb(o['vis']))for o in v['plan']]
 cambio={o['id']:np.array(o['nuevo'])for o in read(pk.CALLE/'verde.json')['cambios']}
 arb=[(o['id'],cambio.get(o['id'],o['raiz']),o['radio'])for o in recorte()if o['flora']]
 ar=np.array([p for i,p,r in arb]);rad=np.array([r for i,p,r in arb])
 ge=np.concatenate(list(d.values()));nom=np.repeat(list(d),[len(r)for r in d.values()])
 suelo=np.concatenate(list(w.values()))
 points=[];aux=[]
 for i,(k,tit,pos,obj)in enumerate(miradores(),1):
  n='V%02d'%i
  if sel and n not in sel:continue
  p=calle(k,pos);dest=calle(k,obj[:2]);target=[dest[0],dest[1],POSE[k][2]+obj[2]]
  ang=np.arange(0,np.pi*2,.24)
  test=np.vstack([p,p+.285*np.c_[np.sin(ang),np.cos(ang)]])
  g=cota(test);z=pisada(suelo,test);y=np.maximum(g,z)
  mm,f=vecino(ge,nom,test[:1],y[:1],1.6)
  so=float(y[0]-g[0])
  r,s=min((a.distance(Point(p)),ref)for ref,a in planos)
  aa=np.linalg.norm(ar-p,axis=1)-rad;j=int(np.argmin(aa))
  mind=min(mm[0],r,aa[j])
  print(n,np.round(pos,2),'cota',round(g[0],3),'+',round(so,3),'dH',round(np.ptp(y),3),'geo',round(mm[0],2),f[0],'P',s,round(r,2),'verde',round(aa[j],2),arb[j][0],flush=True)
  if strict:assert min(g)>1.21 and so<2.71 and np.ptp(y)<.159 and mind>.388,n
  points.append((n,tit,[p[0],y[0],p[1]],[target[0],target[2],target[1]]))
  aux.append(dict(id=n,sector=k,ground=g[0],clear=mind,support=so,local=pos,other=f[0],anterior=ENLACES.get(i)))
 assert 1<=len(points)<=19 and (not sel or len(points)==len(sel))
 return points,aux
if __name__=='__main__':tomas(pk.T/sys.argv[1],strict=len(sys.argv)==2)
