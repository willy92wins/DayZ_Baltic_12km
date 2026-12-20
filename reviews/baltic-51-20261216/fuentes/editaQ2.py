from tallerN import *
from finoN import enlace
from calidadN import alerts
from riosN import case25
import riosN,remateQ,cauceQ5
from remateQ import newIds,comprobar,bajo,cambiar,Q25
last=D/'Q';outp=Q25;editP=tuple(grupos['GIRO'])+newIds
@lru_cache(None)
def extension(i):
 if i==16828843:return np.vstack((terrenoN(i),np.load(outp/f'{i}.npy')))
 return terrenoN(i)
def seq(i):return (outp if i==16828856 or i in newIds else D/'N25')/f'{i}.npz'
def wide(i):
 if i in (16828861,16828862):return geom(i,odol(i))
 return nueva(i)
def around(x,z,L):
 return [*extra(x,z,L),16828861,16828862]
def marcoQ(k):
 return (12187.,8155.,84.) if k=='GIRO' else marcoN(k)
def trama():
 cambiar(bajo)
 for key,r in read(outp/'catalogo.json').items():
  i=int(key);assert i in newIds and i not in familias
  assert r['sha']==code(data(model(i)))
  grupos['GIRO'].append(i);orden[i]=familias[i]='GIRO';idsN.append(i);c25.append(i)
  catalog[i]=r
 assert len(familias)==110 and len(editP)==18
 obra51.m25=seq
 for mod in (obra51,taller51,contrastar51,mezcla51):mod.overlay=extension;mod.meseta=marcoQ
 nueva.cache_clear()
 for i in editP:
  uv1('GIRO',nueva(i)[0].reshape(-1,3)[:,::2])
 r=read(last/'mundo.json')
 assert r['despues']==sha(last/'baltic_trial.wrp') and r['control_humedal']['holgura_minima_humedal_m']>=3.
def materiales():
 trama()
 for n in ('despeje.json','rodadura-L.json','colision-L.json','surcos.json','taludes.json'):
  enlace(salida/n,last/n)
 m=read(salida/'orlas.json');m['modelos']=idsN;save(last/'orlas.json',m)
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
 assert q['regiones']['GIRO']['centro']==list(marcoQ('GIRO')[:2])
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
  row['prefinal']=plan[str(i)]['despues']if str(i)in plan else row['antes']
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
 verificar()
def verificar():
 import costurasQ as cost
 plan=read(last/'comparado.json')
 for i in editP:
  row=plan[str(i)]
  assert not alerts(row)and sha(last/'native/output'/Path(model(i)).name)==row['despues']
  assert sha(last/'project/tramos'/Path(model(i)).name)==row['mlod']
 compiled0=riosN.compiled
 @lru_cache(None)
 def comp(i):
  if i not in editP:return compiled0(i)
  with np.load(last/f'geo/{i}.npz')as f:return [f[k]for k in f.files]
 riosN.compiled=comp
 info=read(salida/'rios.json');info['arroyo25']=case25()
 info['extremos']={'16828843':read(outp/'16828843.json')}
 for i in editP:
  if i in newIds:continue
  v=comp(i);u=compiled0(i)
  assert all(np.array_equal(v[j],u[j])for j in (1,3))or all(0<=contrastar51.simil(v[j],u[j])<=.00004 for j in (1,3)),i
  if i!=16828856 and i!=16828843:assert all(0<=contrastar51.simil(v[j],u[j])<=.00004 for j in (0,2))
 assert all(abs(a[0]-a[1])<.05 for a in info['extremos']['16828843']['anchos'].values())
 orig=cauceQ5.originalN
 cauceQ5.originalN=lambda i:comp(i)if i==16828856 else orig(i)
 q=read(outp/'tramo.json')
 # El borde exterior no incluye las juntas internas de las piezas. Cotejar cada pareja en precisión completa antes de proyectarlas.
 chain=[16828861,*newIds,*cauceQ5.before,16828843]
 q['juntas']={}
 for idx in (1,3):
  st=[cost.medir(i,j,idx)for i,j in zip(chain,chain[1:])]
  caps=cost.juntas(idx)
  assert all(t['n']==2 or(idx==3 and t['a']in (16828861,16828844))for t in st)
  assert all(t['motor_xz']==t['motor_y']==0. and t['planta']<.0000003 and t['altura']<.0000001 for t in st)
  assert all(t['separacion_m']<1.e-7 for t in caps)
  q['juntas'][str(idx)]=dict(coordenadas=st,uniones=caps)
 # Las coordenadas mundiales de cada vértice común coinciden al convertir a float32.
 def mundo(v):return [u.astype('<f4').astype(float)for u in v]
 cauceQ5.originalN=lambda i:mundo(comp(i)if i==16828856 else orig(i))
 parts={i:mundo(comp(i))for i in newIds}
 for j in (1,3):
  faces=np.vstack([q0[j]for q0 in [*parts.values(),cauceQ5.originalN(16828861),cauceQ5.originalN(16828856)]])
  poly=remateQ.sh.union_all(remateQ.sh.polygons(faces[:,:,::2]))
  assert poly.geom_type=='Polygon' and poly.is_valid and not poly.interiors
 q['compilado']=cauceQ5.medidas(parts)
 comprobar(q['compilado'])
 info['codo_bajo']=q
 assert set(map(str,editP)).isdisjoint(read(last/'compatibilidad.json')['piezas_identicas'])
 save(last/'rios.json',info)
 print('25b',info['arroyo25'])
if __name__=='__main__':
 if 'releer'in sys.argv:trama();verificar()
 else:hacer()
