from sSurcos import *
from mundo51 import cab,lzokay
from via import sales,grid,lines
from suelo51 import h0
import struct
# Como en baltic-relieve-20261215/fuentes/relieve.py:33-72, insertar índices al final sin 
# tocar las piezas de catálogo del juego, los identificadores, las clases o el índice de carreteras.
reemplazos={i:f'baltic_water_v30/rl_{i}.p3d'for v in nuevos.values()for i in v}
def nombre(i):return reemplazos.get(i,model(i))
def pin(ns):return code(b''.join(n.encode('ascii')+b'\0'for n in sorted(ns)))
nuevoCat=names+sorted(reemplazos.values())
def arranque():
 assert len(names)==16707 and len(reemplazos)==21 and len(set(nuevoCat))==len(nuevoCat)
 section=read(B/'objetos.json')
 assert pin(names)==section['pin']
 for ns in [names,nuevoCat]:
  assert vv.LARGE_MODEL_INVENTORIES.setdefault(len(ns),pin(ns))==pin(ns)
def licencia():
 lim=np.load(D/'limites.npz');wet,cover,digest=wet0()
 assert digest=='2305690ebdfa08210a02d0ddbde282e92b7297e08ff18dd962c78e82b1b987b3'
 res=[];others=set()
 for n,v in cambiados.items():
  for x,z,h in v:
   p=2047-z//6,x//6
   a=defend(x,z,11.)
   b=sh.box(x-6.,z-6.,x+6.,z+6.)
   assert not a.intersects(b)and not any(lim[k][p]for k in lim if k!='humedal')
   hum0=hum()
   hol=float(np.min(np.hypot(*np.maximum(0.,abs(hum0-[x,z])-9).T)))
   assert hol>=3.0
   e=limites0(n);q=e[np.max(abs(e['matrix'][:,9::2]-[x,z]),1)<6.]
   roots=list(map(int,q['ids']))
   assert set(roots)<=set(nuevos[n]+orillas[n])
   res.append(dict(punto=[x,z],humedal_dilatado=bool(lim['humedal'][p]),clase=int(cover[p]),distancia_min_humedal_m=hol,anclajes=roots,holgura_mas_cercana_m=None if a.is_empty else round(float(a.distance(b)),4)))
 return res
def cruce(meta):
 a=read(root/'compatibilidadR.json')
 assert a['mundo_R']==meta['base_R']
 delta=[]
 for par in sales:
  k=par['k'];s=float(par['s']);u0=float(lines()[k]['width'][par['i']])
  offsets=np.unique(np.clip(np.array([-u0+.04,-2.36,-1.55,-.81,0,.81,1.55,2.36,u0-.04]),-u0+.04,u0-.04))
  Q=grid(k,s+np.arange(-960,961)*.025,offsets).reshape(-1,2)
  near=min(float(lens(Q-[x,z]).min()) for pts in cambiados.values()for x,z,y in pts)
  assert near>100.
  delta.append([k,s,near])
 assert len(delta)==17
 assert set(map(str,reemplazos)).isdisjoint(a['piezas_identicas'])
 a.update(mundo_S=meta['despues'],alturas_identicas=False,alturas_en_los_cruces_identicas=True,distancia_a_los_nodos_nuevos_S=delta)
 save(S/'compatibilidadS.json',a)
 print('distancia mínima a un punto de los 17 cruces',min(u[-1]for u in delta))
def escribe():
 arranque()
 cota=licencia()
 base=root/'baltic_trial.wrp';tgt=S/'baltic_trial.wrp'
 meta=read(root/'mundo.json');basehash=sha(base)
 assert basehash==meta['despues']=='c2e3fc38c8db992142236a66e5a2ae300586d6db1d2da1536d7cc015233bf044'
 head,old,cut=cab(base)
 cambiar(bajo)
 assert np.array_equal(old['heights'],ground)
 anterior,first,road=vv.world_sections(head,base.stat().st_size)
 pos=old['offset'];assert old['count']==2584973
 stream=np.memmap(base,dtype=vv.DTYPE,mode='r',offset=pos,shape=(len(tab),))
 assert np.array_equal(stream['ids'],ids)and np.array_equal(stream['model'],tab['model'])
 assert (np.any(stream['matrix']!=tab['matrix'],axis=1)).sum()==13
 idx=head.index(names[0].replace('/',chr(92)).encode()+b'\0')-4
 before=b''.join(n.replace('/',chr(92)).encode()+b'\0'for n in names)
 assert struct.unpack_from('<I',head,idx)[0]==len(names)and head[idx+4:first]==before
 added=b''.join(n.replace('/',chr(92)).encode()+b'\0'for n in nuevoCat[len(names):])
 cambios()
 assert np.sum(ground!=old['heights'])==6 and np.sum(ground!=h0)==13
 block=lzokay.compress(ground[::-1].tobytes());assert lzokay.decompress(block,ground.nbytes)==ground[::-1].tobytes()
 top=head[:cut-len(old['sections']['height'])]+block+head[cut:idx]+struct.pack('<I',len(nuevoCat))+before+added+head[first:pos]
 a=stream.copy()
 for i,name in reemplazos.items():
  j,=np.nonzero(ids==i)[0]
  assert names[a[j]['model']].startswith('dz/water/streambed/')
  a['model'][j]=nuevoCat.index(name);a['matrix'][j,:9]=np.eye(3).ravel()
 assert np.array_equal(a['matrix'][:,9:],stream['matrix'][:,9:]) and set(map(int,a['ids'][a['model']!=stream['model']]))==set(reemplazos)
 with base.open('rb') as s:
  s.seek(pos+a.nbytes)
  fin=s.read();assert len(fin)==old['map_size']
 if not tgt.exists():
  with tgt.open('xb')as f:
   f.write(top);f.write(a);f.write(fin)
 with tgt.open('rb')as f:
  raw=f.read(32<<20)
  actual,j,r=vv.world_sections(raw,tgt.stat().st_size)
  f.seek(actual['offset']+a.nbytes);assert f.read()==fin
 now=np.memmap(tgt,dtype=vv.DTYPE,mode='r',offset=actual['offset'],shape=(len(tab),))
 assert actual['offset']==len(top) and actual['names']==nuevoCat and actual['count']==len(now)
 assert np.array_equal(now,a) and np.array_equal(actual['heights'],ground)
 assert actual['materials']==old['materials'] and all(old['sections'][k]==actual['sections'][k] for k in old['sections']if k!='height')
 assert raw[j:r]==head[first:road]and raw[r:len(top)]==head[road:pos]
 coords=[(x,z)for pts in cambiados.values()for x,z,_ in pts]
 meta['nodos']+=[[x,z,float(h0[2047-z//6,x//6]),float(ground[2047-z//6,x//6])]for x,z in coords]
 meta['preservadas']=int(np.sum(ground==h0))
 meta['sin_mas_cambios_N']=meta.pop('sin_mas_cambios')
 meta['resto_K']=meta.pop('resto')
 meta.update(base_R=basehash,despues=sha(tgt),mismos_centros_R=True,celdas_S=cota,worldcover_S=wet0()[2],catalogo_S=pin(nuevoCat),inserciones={str(i):p for i,p in reemplazos.items()},clases_S=code(raw[j:r]),ejes_S=code(raw[r:len(top)]),final_S=code(fin),corteS=len(top))
 save(S/'mundo.json',meta)
 print('WRP',meta['despues'],len(meta['nodos']),len(nuevoCat),meta['preservadas'],flush=True)
 cruce(meta)
if __name__=='__main__':escribe()
