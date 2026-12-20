"""Tanda 07 a 16. El origen de cada oficio se elige con la huella y el acceso reales."""
from diez20 import *
from sembrar20 import asiento,caja,plantar,grabar_plan,Brigada
from lotes20 import pieza,activa
PUNTOS={
 7:(7553.8,11075.85,79.),
 8:(1899.65,7342.4,134.),
 9:(1148.55,7003.9,194.),
 10:(10258.1,7845.6,-71.),
 11:(8138.,8091.5,23.),
 12:(2559.75,4757.81,-12.),
 13:(8445.55,6186.85,154.),
 14:(5644.55,4509.7,175.),
 15:(4775.9,5426.85,-84.),
 16:(11435.6,2025.2,-28.)}
DIEZ={i:Lugar('%02d'%i,x,z,a,float(cot([x,z])),32,str(i))for i,(x,z,a)in PUNTOS.items()}
ALERO=HITOS+'blc_slantsy_cover.p3d'
def grupo(i):
 # Las rotaciones del plano del carrusel están expresadas en sentido trigonométrico.
 return [('',0.,0.,0.)]+{
  10:[('_cargado',.97,0.,0.)],
  11:[('_ASIENTO',2.43,-1.34,21.7724),('_VALLA',-2.238995,2.355717,-43.5448),('_VALLA',2.238995,2.355717,43.5448)]
 }.get(i,[])
def cargar(i):
 ficha=activa(i)
 RUT.update(ficha['modelos'])
 return ficha
def base_suelo(i,s):
 v=s.v['V']
 if i==13: # La tabla caída está a ras de suelo. El poste penetra seis centímetros.
  ok=abs(v[:,1])<.001
  if ok.sum()>=3:return ok
 return v[:,1]<=v[:,1].min()+.0003
def montar(i,q):
 l=DIEZ[i];d=cargar(i)
 tag='Oficio.%02d'%i
 lote=[]
 for suf,x,z,g in grupo(i):
  n='Land_BLT_Vida_%02d'%i+suf
  assert n in d['modelos'],(i,n,d['modelos'].keys())
  s=forma(n);v=s.v['V'];low=base_suelo(i,s)
  assert d['paquete']['compilado'][s.r.split('/',1)[1]]==s.sha
  R,h=asiento(l,v[low],x,z,g,.001,i in (7,8))
  if i==7:h=0.
  if i==12:R,h=mat(l.a),.042
  reg=q.pon(l,n,x,z,g,h=h,R=R,t='oficio',ref=tag+suf+(('.I'if x<0 else '.D')if suf=='_VALLA'else ''))
  lote.append(reg)
 if i==12:lote.append(q.pon(l,ALERO,0.,0.,h=0.,ref='P14.alero',t='resguardo'))
 return lote
def medir(i,lote):
 l=DIEZ[i];huellas=[];suelos=[]
 for r in lote:
  n=r['nombre'];s=forma(n);m=r['matrix'];p=caja(s,m,l);huellas.append(p)
  assert r['sha']==s.sha
  w=s.mundo(m);v=s.v['V'];low=base_suelo(i,s)
  if i==12 and n!=ALERO:
   tapa=forma(ALERO);vt=tapa.v['V']
   nivel=vt[abs(vt[:,1]-.042)<.00015]
   assert len(nivel)>=4 and sh.convex_hull(sh.multipoints(nivel[:,::2])).contains(sh.convex_hull(sh.multipoints(v[low,::2])))
   d=w[low,1]-l.y-nivel[:,1].mean()
  else:d=w[low,1]-cot(w[low,::2],previo()[1])
  mm=[float(d.min()*1000),float(d.max()*1000)]
  suelos.append(dict(id=r['id'],nombre=n,origen=r['origen'],rumbo=r['rumbo'],modelo=s.r,soportes=len(d),apoyo_mm=mm))
  print(i,n,'mm',np.round(mm,2),'n',len(d),flush=True)
  if n==ALERO:assert d.max()<-.27 and d.min()>-.47
  elif i==7:assert d.max()<-.35 and d.min()>-.46
  elif i==9:assert -.09<d.min() and d.max()<-.036
  elif i==8:assert -.062<d.min() and d.max()<.002
  elif i==13 and v[low,1].min()<-.05:assert d.max()<-.038 and d.min()>-.084
  else:assert d.max()<.003 and d.min()>-.025
 if i==12:
  assert len(lote)==2
  # Ni la chapa trasera ni el tejado atraviesan el tablero o las lámparas.
  a=forma(ALERO);b=forma(lote[0]['nombre']);v=b.v['V']
  assert v[:,0].min()>-1.83 and v[:,0].max()<1.83 and v[:,2].max()<.64
  assert v[:,1].max()+.042<2.11
  t=a.v['V'][a.f['V']]
  assert not np.any((t[:,:,0].min(1)<1.618)&(t[:,:,0].max(1)>-1.51)&(t[:,:,2].min(1)<.45)&(t[:,:,2].max(1)>-.46)&(t[:,:,1].min(1)<2.11)&(t[:,:,1].max(1)>.043))
 else:
  assert all(q.distance(r)>.054 for j,q in enumerate(huellas) for r in huellas[j+1:])
 pol=sh.union_all(huellas);u=l.forma(pol)
 via={k:a.distance(u)for k,a in l.red(52).items()}
 hu=sh.get_coordinates(pol)
 z=cercano(i,l.p,120)
 dc=min([dist[0]for dist in z.values()if dist]+[120.])-np.linalg.norm(hu,axis=1).max()
 print(i,'pasos', {t:round(v,2)for t,v in via.items()},'agua',round(dc,2),flush=True)
 for t,v in via.items():assert v>dict(principales=5.8,carreteras=5.3,pistas=2.18,caminos=1.49,senderos=1.17,tren=7.8,playa=1.6)[t],(t,v)
 assert dc>4. and (i not in(8,9,15)or cot(l.w(hu)).min()>1.70)
 return dict(ref=REFERENCIAS[i-7],origen=[*l.p,l.y],rumbo=l.a,grupo=suelos,red=via,protecciones=z,margen=float(dc))
def diez(doc):
 from cuatro import ens
 q=Brigada();q.objs=doc['nuevos']
 for i in DIEZ:
  lote=montar(i,q)
  doc['oficios'][i]=medir(i,lote)
 doc['toca']=sorted(set(doc['toca'])|{int(ens.tile(o['matrix']))for o in q.objs})
 doc['piezas']=LOTE;doc['lote']=sha(Z/LOTE/'piezas.json')
 return doc
if __name__=='__main__':
 if sys.argv[1]=='medir':
  for n in sys.argv[2:]:
   i=int(n);medir(i,montar(i,Brigada()))
 else:
  d=diez(plantar());grabar_plan(d,*sys.argv[1:])
