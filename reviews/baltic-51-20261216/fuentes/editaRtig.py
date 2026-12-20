from tallerN import *
from finoN import enlace
from calidadN import alerts
from riosN import case25
import riosN,remateR,cauceR
from remateR import newIds,comprobar,bajo,cambiar,Q25
last=D/'Rtig';outp=Q25;ki=(16826258,16826259)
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
 if i==16831530:
  path=last/'16831530.npy'
  assert sha(path)==read(last/'curvas.json')['final']
  return np.load(path)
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
 old0=read(D/'R'/'mezcla.json')
 prev=np.asarray(Image.open(D/'R'/'pesos/riberas51_mask.png').convert('RGB'))
 def campoP(k):
  if k=='T102':return antescampo(k)
  x,z=tilepos(k)
  return prev[z:z+N,x:x+N],old0['regiones'][k]
 mezcla51.field=campoP
 mezcla51.nueva=wide;mezcla51.extra=around
 if not (last/'mezcla.json').exists():mezcla51.write_assets(last)
 tile,info0=antescampo('ORER');tx,tz=tilepos('ORER')
 maskR=np.asarray(Image.open(last/'pesos/riberas51_mask.png').convert('RGB'))
 assert np.array_equal(maskR[tz:tz+N,tx:tx+N],tile)
 docs['asignacion']['16831530'].update(archivo=sha(last/'16831530.npy'),nuevos=len(extension(16831530)))
 docs['union_tigoda']=read(last/'curvas.json')
 for j,n in enumerate(['T102-0','T102-2']):
  p=docs['entradas'][n]
  p.update(codigo=code(extension(16831530).tobytes()),sistema='Union',despues=docs['union_tigoda']['casos'][j],tolerancia_m=.005)
 save(last/'orillasR.json',docs)
 enlace(salida/'project'/capaN,last/'project'/capaN)
 q=read(last/'mezcla.json')
 assert q['regiones']['GIRO']['centro']==list(marcoQ('GIRO')[:2])
 assert q['rvmat']==old0['rvmat']and q['mascara']!=old0['mascara']

 p0=textura((D/'R'/'project'/pesos).read_bytes());p1=textura((last/'project'/pesos).read_bytes())
 p1=p1.copy()
 for k in ('T102',):
  x,z=tilepos(k)
  assert q['regiones'][k]['lado']==marcoQ(k)[2]
  p1[z:z+N,x:x+N]=p0[z:z+N,x:x+N]
 assert np.array_equal(p0,p1)
def grupo():
 materiales()
 taller51.aluvion=aluv;taller51.build=crear
 taller51.nueva=wide;taller51.extra=around
 i=16831530
 taller51.make(last,[i])
 row=read(last/f'reglas/{i}.json')
 if not (last/'native.log').exists():native(last)
 for n in ('geo','verificadosODOL'):(last/n).mkdir(exist_ok=True)
 contrastar51.capa=capa
 q=contrastar51.verify_one(last,i,row)
 assert not alerts(q),q
 q['prefinal']=read(salida/'comparado.json')[str(i)]['despues']
 save(last/f'verificadosODOL/{i}.json',q)
 print('control',q)
if __name__=='__main__':grupo()
