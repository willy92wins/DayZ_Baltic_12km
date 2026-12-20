from tallerN import *
from finoN import enlace
from calidadN import alerts
from riosN import case25
import riosN,remateR,cauceR
from remateR import newIds,comprobar,bajo,cambiar,Q25
last=D/'R';outp=Q25;ki=(16826258,16826259)
final=D/'focosR/Rfinal'
docs=read(final/'registro.json')
desdobla=16820631
docs['asignacion'][str(desdobla)]=docs['asignacion'].pop('16820633')
docs['asignacion'][str(desdobla)]['origen']=0
for v in docs['entradas'].values():
 if v['i']==16820633:v['i']=desdobla
orden[desdobla]='ORER'
parches=tuple(map(int,docs['asignacion']))
temas={'GIRO'}|{orden[i]for i in parches}
bordes={int(i):v for i,v in read(D/'anilloR/informe.json').items()}
editP=[]
alias={}
@lru_cache(None)
def extension(i):
 if i==16828843:return np.vstack((terrenoN(i),np.load(outp/f'{i}.npy')))
 if i not in parches:return terrenoN(i)
 path=final/f'{16820633 if i==desdobla else i}.npy'
 assert sha(path)==docs['asignacion'][str(i)]['archivo']
 return np.vstack((terrenoN(i),np.load(path)))
def seq(i):return (D/'Rk' if i in ki else outp if i==16828856 or i in newIds else D/'N25')/f'{i}.npz'
@lru_cache(88)
def wide(i):
 if i in bordes and i not in catalog:
  p=D/'anilloR'/f'{i}.npz'
  assert sha(p)==bordes[i]['fichero'] and code(data(model(i)))==bordes[i]['sha']
  with np.load(p)as f:return [f[k]for k in f.files]
 if i in (16828861,16828862):return geom(i,odol(i))
 return nueva(i)
def around(x,z,L):
 return sorted(set([*extra(x,z,L),16828861,16828862,*parches,*bordes]))
def marcoQ(k):
 return alias[k] if k in alias else marcoN(k)
def trama():
 cambiar(bajo)
 last.mkdir(exist_ok=True,parents=True)
 for ns in ('mundo.json','baltic_trial.wrp'):
  enlace(D/'Q'/ns,last/ns)
 r=read(last/'mundo.json')
 assert r['despues']==sha(last/'baltic_trial.wrp') and r['control_humedal']['holgura_minima_humedal_m']>=3.
 for key,r in read(outp/'catalogo.json').items():
  i=int(key);assert i in newIds and i not in familias
  assert r['sha']==code(data(model(i)))
  grupos['GIRO'].append(i);orden[i]=familias[i]='GIRO';c25.append(i)
  catalog[i]=r
 for i in ki:
  assert i not in familias and catalog[i]['sha']==code(data(model(i))) and i not in hcat
  grupos['KUREYA'].append(i);orden[i]=familias[i]='KUREYA';c25.append(i)
 assert desdobla not in familias and np.sum(tab['model']==item(desdobla)['model'])==1 and desdobla not in hcat
 assert np.array_equal(pose(desdobla)[:3],np.eye(3))and catalog[desdobla]['geo']==catalog[16819847]['geo']
 assert set(catalog[desdobla]['v'])==set(catalog[16819847]['v']) and catalog[desdobla]['sha']==code(data(model(desdobla)))
 grupos['ORER'].append(desdobla);familias[desdobla]='ORER';adopta.add(desdobla)
 assert len(familias)==113 and len(parches)==17
 obra51.m25=seq
 for mod in (obra51,taller51,contrastar51,mezcla51):mod.overlay=extension;mod.meseta=marcoQ
 nueva.cache_clear()
 old=read(salida/'mezcla.json')['regiones']
 changed=set(parches)|set(grupos['GIRO'])|set(ki)
 for k in sorted(temas):
  orig=old[k]
  x,z=orig['centro'];l=orig['lado']
  t=np.vstack([nueva(i)[0]for i in grupos[k]if len(nueva(i)[0])]).reshape(-1,3)[:,::2]
  alias[k]=x,z,l
  if k=='GIRO':alias[k]=12187.,8155.,84.
  elif np.max(abs(t-[x,z]))>.47*l:
   lo=t.min(0);hi=t.max(0);c=(lo+hi)*.5
   alias[k]=float(c[0]),float(c[1]),float(np.ceil(np.max(hi-lo)*1.076+3.))
  if (x,z,l)!=alias[k]:
   print('proyeccion',k,l,alias[k],flush=True);changed.update(grupos[k])
  uv1(k,t)
 editP.extend(sorted(changed))
 for i in editP:
  if i not in idsN:idsN.append(i)
 assert len(idsN)==len(set(idsN)) and all(i not in ext for i in editP)
 assert 16817669 not in editP
 print('Tramos',len(editP),'editados en esta fase',len(idsN),flush=True)
 comp=read(D/'Q/compatibilidad.json')
 assert set(map(str,editP)).isdisjoint(comp['piezas_identicas'])
 comp.update(mundo_R=read(last/'mundo.json')['despues'],ediciones_finales_ajenas_a_rodadura=editP)
 assert comp['mundo_R']==comp['mundo_Q']
 save(last/'compatibilidadR.json',comp)
def materiales():
 trama()
 for n in ('despeje.json','rodadura-L.json','colision-L.json','surcos.json','taludes.json'):
  enlace(salida/n,last/n)
 m=read(salida/'orlas.json');m['modelos']=idsN;m['geometria']=sorted(set(m['geometria'])|temas);m['material_nuevo']=sorted(set(m['material_nuevo'])|temas);save(last/'orlasR.json',m)
 old0=read(salida/'mezcla.json')
 prev=np.asarray(Image.open(salida/'pesos/riberas51_mask.png').convert('RGB'))
 def campoP(k):
  if k in temas:return antescampo(k)
  x,z=tilepos(k)
  return prev[z:z+N,x:x+N],old0['regiones'][k]
 mezcla51.field=campoP
 mezcla51.nueva=wide;mezcla51.extra=around
 if not (last/'mezcla.json').exists():mezcla51.write_assets(last)
 tile,info0=antescampo('ORER');tx,tz=tilepos('ORER')
 maskR=np.asarray(Image.open(last/'pesos/riberas51_mask.png').convert('RGB'))
 assert np.array_equal(maskR[tz:tz+N,tx:tx+N],tile)
 save(last/'orillasR.json',docs)
 enlace(salida/'project'/capaN,last/'project'/capaN)
 q=read(last/'mezcla.json')
 assert q['regiones']['GIRO']['centro']==list(marcoQ('GIRO')[:2])
 assert q['rvmat']==old0['rvmat']and q['mascara']!=old0['mascara']

 p0=textura((salida/'project'/pesos).read_bytes());p1=textura((last/'project'/pesos).read_bytes())
 p1=p1.copy()
 for k in temas:
  x,z=tilepos(k)
  assert q['regiones'][k]['lado']==marcoQ(k)[2]
  p1[z:z+N,x:x+N]=p0[z:z+N,x:x+N]
 assert np.array_equal(p0,p1)
def hacer():
 materiales()
 taller51.aluvion=lambda i,h,t,p:0 if i==desdobla else aluv(i,h,t,p)
 taller51.build=crear
 taller51.nueva=wide;taller51.extra=around
 if 'or' in sys.argv:
  taller51.make(last,[desdobla,16820633]);return
 taller51.make(last,editP)
 rows=read(salida/'fuentes.json')
 for i in editP:rows[str(i)]=read(last/f'reglas/{i}.json')
 save(last/'fuentes.json',rows)
 if not (last/'native.log').exists():native(last)
 for n in ('geo','verificadosODOL'):(last/n).mkdir(exist_ok=True)
 plan=read(salida/'comparado.json')
 for i in editP:
  contrastar51.capa=capaN if orden[i]in claras else capa
  row=contrastar51.verify_one(last,i,rows[str(i)])
  assert not alerts(row),row
  row['prefinal']=plan[str(i)]['despues']if str(i)in plan else row['antes']
  if i in parches or i in ki:assert row['prefinal']!=row['despues']
  print('leido',i,max(row['distancias_m']),max(row['error_uv_m']),flush=True)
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
 import costurasR as cost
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
  if i in newIds or i in ki:continue
  v=comp(i);u=compiled0(i)if i!=desdobla else geom(i,odol(i))
  assert all(np.array_equal(v[j],u[j])for j in (1,3))or all(0<=contrastar51.simil(v[j],u[j])<=.00004 for j in (1,3)),i
  if i!=16828856 and i!=16828843 and i not in parches:assert all(0<=contrastar51.simil(v[j],u[j])<=.00004 for j in (0,2))
 assert all(abs(a[0]-a[1])<.05 for a in info['extremos']['16828843']['anchos'].values())
 orig=cauceR.originalN
 cauceR.originalN=lambda i:comp(i)if i==16828856 else orig(i)
 q=read(outp/'tramo.json')
 # El borde exterior no incluye las juntas internas de las piezas. Cotejar cada pareja en precisión completa antes de proyectarlas.
 chain=[16828861,*newIds,*cauceR.before,16828843]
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
 cauceR.originalN=lambda i:mundo(comp(i)if i==16828856 else orig(i))
 parts={i:mundo(comp(i))for i in newIds}
 for j in (1,3):
  faces=np.vstack([q0[j]for q0 in [*parts.values(),cauceR.originalN(16828861),cauceR.originalN(16828856)]])
  poly=remateR.sh.union_all(remateR.sh.polygons(faces[:,:,::2]))
  assert poly.geom_type=='Polygon' and poly.is_valid and not poly.interiors
 q['compilado']=cauceR.medidas(parts)
 comprobar(q['compilado'])
 info['codo_bajo']=q
 assert set(map(str,editP)).isdisjoint(read(last/'compatibilidadR.json')['piezas_identicas'])
 from contrastR import rioK,casos,huellas
 info['kr']=rioK(comp,mundo)
 info['orillas_finales']=casos()
 huellas()
 save(last/'rios.json',info)
 print('25b',info['arroyo25'])
if __name__=='__main__':
 if 'pre'in sys.argv:trama()
 elif 'releer'in sys.argv:trama();verificar()
 else:hacer()
