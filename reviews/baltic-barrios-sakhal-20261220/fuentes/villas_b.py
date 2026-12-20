"""Casas sobre la parcela, trazado definitivo de los accesos y testigo de la esquina de Kingisepp."""
from seleccion_b import *
from humedad_b import PROT
KASA=19402561
def esquina(s):
 j,=[i for i in s.fijos if s.row(i)['ids']==KASA]
 row=s.row(j);antes=row['matrix']
 t='s103';d=MED[t]
 f=forma(d['path']);old=forma(N[row['model']])
 assert old.n==VAR['clases'][d['clase']]['original']
 o,r=marco(antes,old);ang=float(np.rad2deg(np.arctan2(-r[0,2],r[0,0])))
 p=o[::2];a,b=d['entrada']@r[::2,::2]+p
 cota=cot(np.array(d['peldaños'])[:,:2]@r[::2,::2]+p,H)[0]+.008
 assert -.055<cota-o[1]<.02
 ini=sh.Point(a,b);n,i,v=min([(y,i,g)for i,(y,g)in enumerate(s.vias)if y=='carreteras'],key=lambda x:x[2].distance(ini))
 x=v.interpolate(v.project(ini));paso=np.linspace(x.coords[0],[a,b],16)
 g=sh.Polygon(np.array(d['area'])@r[::2,::2]+p)
 assert g.distance(sh.LineString(paso))>.1 and all(g.distance(o)>.18 for u,(n,o)in s.fijos.items()if u!=j)
 assert min(g.distance(sh.Point(z))-max(rr)for z,rr in zip(s.xz,s.rad))>.05
 return [dict(tipo=t,p=p,angulo=ang,y=cota,prioridad=0.,via=n,segmento=i,patio=x.distance(ini),acceso=paso,grad=np.max(np.abs(np.diff(cot(paso,H)))/dist(np.diff(paso,axis=0))),lado=0,centro=p+np.array(d['centro'])[::2]@giro(ang),cambio=dict(id=KASA,indice=int(j),prevpath=old.n,antes=antes,anterior=old.sha,base=VAR['clases'][d['clase']]['base'],origen=o))]
def molde(datos):
 f=MED[datos['tipo']];r=mat(datos['angulo']);p=np.array(datos['p']);a=np.asarray(f['centro']);o=np.array([p[0],datos['y'],p[1]])
 return np.r_[r.ravel(),o+a@r].astype('<f4')
def origen(d):
 f=MED[d['tipo']];m=np.asarray(d['matrix'])
 return (m[9:]-np.asarray(f['centro'])@m[:9].reshape(3,3))[::2]
def alzado(d,p):
 return np.asarray(p)@np.asarray(d['matrix'][:9]).reshape(3,3)[::2,::2]+origen(d)
def casa(d):return sh.Polygon(alzado(d,MED[d['tipo']]['area']))
def paso(d):return sh.LineString(np.vstack([d['acceso'][:-1],alzado(d,ruta(d['tipo']))]))
def cuerpos(casas):
 return sh.union_all([casa(d)for d in casas]),sh.union_all([paso(d)for d in casas])
def bloque(carpeta):
 resultado={};i=0
 for k,v in BARRIO.items():
  s=Solar(k)
  l=esquina(s)if k=='L0103'else read(T/carpeta/(k+'.json'))
  assert v['tipos']==[z['tipo']for z in l]
  for j,d in enumerate(l):
   f=MED[d['tipo']];m=molde(d)
   d.update(localidad=POB[k]['nombre'],k=k,ref=k+'-'+chr(65+j),path=f['path'],sha=f['sha'],clase=f['clase'],matrix=m)
   assert dist(origen(d)-d['p'])<.001 and dist(alzado(d,f['entrada'])-d['acceso'][-1])<.001
   assert d['grad']<.165
   if 'cambio'in d:
    d.update(d['cambio']);del d['cambio']
   else:i+=1
  resultado[k]=l
 print(len(resultado),'localidades',i,'altas',len(POB),'dentro del plan',flush=True)
 for k in ('L0103','L1883','L0104','L0092','L0000'):
  print(k,[(i['tipo'],np.round(i['p'],1).tolist(),round(i['y'],2))for i in resultado[k]])
 return resultado
if __name__=='__main__':save(T/sys.argv[1]/'viviendas.json',bloque(sys.argv[1]))
