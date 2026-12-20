from tallerN import *
from finoN import enlace
from calidadN import alerts
from riosN import case25
import riosN
last=D/'P';outp=D/'P25f';editP=(16828843,16828856)
@lru_cache(None)
def extension(i):
 if i==16828843:return np.vstack((terrenoN(i),np.load(outp/f'{i}.npy')))
 return terrenoN(i)
def seq(i):return (outp if i==16828856 else D/'N25')/f'{i}.npz'
def wide(i):
 if i in (16828858,16828859,16828860):return geom(i,odol(i))
 return nueva(i)
def around(x,z,L):
 return [*extra(x,z,L),16828858,16828859,16828860]
def trama():
 fijar()
 if not seq(16828856).is_file():
  i=16828856;g,w1,r,u=nueva(i)
  a=np.load(outp/f'{i}.npy')
  np.savez(seq(i),np.vstack([g,a]),w1,np.vstack([r,a]),u)
 obra51.m25=seq
 for mod in (obra51,taller51,contrastar51,mezcla51):mod.overlay=extension
 nueva.cache_clear()
 for i in editP:
  assert np.max(abs((nueva(i)[0][:,:,0]-marcoN('GIRO')[0])/marcoN('GIRO')[2]))<.475
def materiales():
 trama()
 for n in ('baltic_trial.wrp','mundo.json','orlas.json','despeje.json','compatibilidad.json','rodadura-L.json','colision-L.json','surcos.json','taludes.json'):
  enlace(salida/n,last/n)
 old0=read(salida/'mezcla.json')
 prev=np.asarray(Image.open(salida/'pesos/riberas51_mask.png').convert('RGB'))
 def campoP(k):
  if k=='GIRO':return antescampo(k)
  x,z=tilepos(k)
  return prev[z:z+N,x:x+N],old0['regiones'][k]
 mezcla51.field=campoP
 mezcla51.nueva=wide;mezcla51.extra=around
 if not (last/'mezcla.json').exists():mezcla51.write_assets(last)
 enlace(salida/'project'/capaN,last/'project'/capaN)
 q=read(last/'mezcla.json')
 assert q['regiones']['GIRO']['centro']==old0['regiones']['GIRO']['centro']
 assert q['rvmat']==old0['rvmat']and q['mascara']!=old0['mascara']
 x,z=tilepos('GIRO')
 p0=textura((salida/'project'/pesos).read_bytes());p1=textura((last/'project'/pesos).read_bytes())
 p1=p1.copy();p1[z:z+N,x:x+N]=p0[z:z+N,x:x+N]
 assert np.array_equal(p0,p1)
def hacer():
 materiales()
 taller51.aluvion=aluv;taller51.build=crear
 taller51.nueva=wide;taller51.extra=around
 taller51.make(last,editP)
 rows=read(salida/'fuentes.json')
 for i in editP:rows[str(i)]=read(last/f'reglas/{i}.json')
 save(last/'fuentes.json',rows)
 if not (last/'native.log').exists():native(last)
 for n in ('geo','verificadosODOL'):(last/n).mkdir(exist_ok=True)
 plan=read(salida/'comparado.json')
 for i in editP:
  contrastar51.capa=capaN
  row=contrastar51.verify_one(last,i,rows[str(i)])
  assert not alerts(row),row
  row['prefinal']=plan[str(i)]['despues']
  assert row['prefinal']!=row['despues']
  print('modelo',i,row['distancias_m'],row['otras_caras']if 'otras_caras'in row else [],row['error_uv_m'])
  save(last/f'verificadosODOL/{i}.json',row)
  plan[str(i)]=row
 for u,r in plan.items():
  i=int(u)
  if i in editP:continue
  name=Path(model(i)).name
  for n in ['native/output/'+name]+(['project/tramos/'+name]if i in idsN else [])+(['geo/'+str(i)+'.npz']if i in idsN and i in familias else []):
   enlace(salida/n,last/n)
 save(last/'comparado.json',plan)
 compiled0=riosN.compiled
 @lru_cache(None)
 def comp(i):
  if i not in editP:return compiled0(i)
  with np.load(last/f'geo/{i}.npz')as f:return [f[k]for k in f.files]
 riosN.compiled=comp
 info=read(salida/'rios.json');info['arroyo25']=case25()
 info['extremos']={str(i):read(outp/f'{i}.json')for i in editP}
 for i in editP:
  v=comp(i);u=compiled0(i)
  assert all(np.array_equal(v[j],u[j])for j in (1,3))or all(0<=contrastar51.simil(v[j],u[j])<=.00004 for j in (1,3))
  z=info['extremos'][str(i)]
  assert all(abs(a[0]-a[1])<.05 for a in z['anchos'].values())
 save(last/'rios.json',info)
 print('25b',info['arroyo25'])
if __name__=='__main__':hacer()
