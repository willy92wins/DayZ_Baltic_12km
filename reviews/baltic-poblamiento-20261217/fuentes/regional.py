from nativo import render
from calzada import vinculos,CARPETA,PROJ
import _winapi
from montar import *
from anclas import MUESTRA
def tile(mat):
 xy=np.asarray(mat)[...,[9,11]]
 ids=(np.floor(xy/48)).astype('i')
 assert np.all((ids>=0)&(ids<256))
 return ids[...,1]*256+ids[...,0]
def expandir(ids,k):
 base=np.zeros(256**2,bool);base[list(ids)]=True
 if k==0:return base
 return ndi.maximum_filter(base.reshape(256,256),size=2*k+1).ravel()
def actos(ob,items,h):
 extra={}
 toca=set(tile(np.stack([o['matrix']for o in items])).tolist())
 for k in 'MBU':
  info=dict(np.load(D0/('traslado'+k+'.npz')))
  assert np.array_equal(info['antes'],ob[info['keys']])
  for row in info['despues']:
   i=int(row['ids']);assert i not in extra
   extra[i]=row
  for v in ('antes','despues'):toca.update(tile(info[v]['matrix']).tolist())
 jj,ii=np.where(alturas()!=h)
 toca.update((ii//8+256*((2047-jj)//8)).tolist())
 return extra,toca
def seleccionar(buf,items,h):
 (s,ini,pr),ob=abrir(buf)
 e,toca=actos(ob,items,h)
 radio=expandir(toca,3)
 orden=vv.tile_order()
 longitudes=np.diff(np.r_[s['object_tiles'].ravel()[orden],ob.nbytes]).astype(int)
 assert np.all(longitudes%64==0)and longitudes.sum()==ob.nbytes
 itile=np.repeat(orden,longitudes//64)
 indices=np.flatnonzero(radio[itile])
 xz0=ob['matrix'][indices,9::2].astype(float)
 # El motor asigna algunos pivotes situados exactamente en la costura a la tesela anterior.
 desfase=xz0-48*np.column_stack((itile[indices]%256,itile[indices]//256))
 assert (desfase>=0).all()and(desfase<=48).all()
 local=ob[indices].copy()
 indices=local['ids'].tolist()
 assert set(e).issubset(indices)
 for i,j in enumerate(indices):
  if j in e:local[i]=e[j]
 print('teselas con obra',len(toca),'entorno',int(radio.sum()),'objetos',len(local),'alterados',len(e),'altas',len(items),'modelos previos',len(np.unique(local['model'])),flush=True)
 return sorted(toca),local
def proyecto(caja,local,items):
 proj=caja/'project'
 world=proj/WORLD
 world.mkdir(parents=True,exist_ok=True)
 vinculos(proj)
 f=PROJ/WORLD/'config.cpp'
 put(world/'config.cpp',f.read_bytes())
 for k in ['data']:
  dest=world/k
  if not dest.exists():_winapi.CreateJunction(str((PROJ/WORLD/k).resolve(strict=True)),str(dest))
  assert dest.is_junction()and dest.samefile(PROJ/WORLD/k)
 m=read(D0/'anclas.json')['datos'];shas={}
 invent=nombres()
 for i in np.unique(local['model']):
  n=invent[i]
  if n.startswith('dz/'):
   shas[n]=sha(proj/n)
   if int(i)in flora():assert shas[n]==flora()[int(i)]['sha']
  else:
   assert n in m,n
   src=MUESTRA/n
   assert sha(src)==m[n],n
   put(proj/n,src.read_bytes());shas[n]=m[n]
 for x in items:
  n=x['path']
  if n.startswith(WORLD+'/locales/'):
   src=TALLER/CARPETA/'native/output'/x['nombre']
   assert sha(src)==x['sha']
   put(proj/n,src.read_bytes())
 return proj,shas
def preparar_zonas(caja):
 h,g=firme()
 items=read(D0/'implantar.json')
 t=time.monotonic()
 print(caja,'preparando',flush=True)
 toca,local=seleccionar(WRP.read_bytes(),items,h)
 proj,shas=proyecto(caja,local,items)
 todo=[dict(path=nombres()[o['model']],sha=shas[nombres()[o['model']]],matrix=o['matrix'],id=int(o['ids']))for o in local]
 todo.extend(items)
 save(caja/'entrada_sector.json',dict(toca=toca,previo=PIN,nuevos=items,terreno=code(h.tobytes()),cambios=shas,archivos=BASE['archivos']))
 print('cabecera',round(time.monotonic()-t,1),len(todo),flush=True)
 path=render(h,todo,caja,proj)
 data=path.read_bytes()
 s,ini,pr=vv.world_sections(data,len(data))
 ob=np.frombuffer(data,dtype=vv.DTYPE,offset=s['offset'],count=s['count'])
 print('relectura',s['count'],len(s['names']),s['max_id'],s['map_size'],len(s['peaks']),len(s['materials']))
 assert np.array_equal(s['heights'],h)
 assert set(ob['ids'])==set(x['id']for x in todo)and len(ob)==len(todo)
 orig={x['id']:x for x in todo}
 for row in ob:
  reg=orig[row['ids']];assert s['names'][row['model']]==reg['path']
 delta=abs(ob['matrix']-np.stack([orig[i]['matrix']for i in ob['ids']]))
 print('máxima diferencia',np.round(np.max(delta,0),6).tolist())
 if delta.max()>.005:
  for i in np.flatnonzero(delta.max(1)>.01)[:4]:
   print(ob['ids'][i],orig[ob['ids'][i]]['path'],ob['matrix'][i].tolist())
 print('símbolos',s['map_size'],'clases',struct.unpack_from('<I',data,ini)[0],'teselas por banderas',Counter(s['persistent']).most_common(6),flush=True)
if __name__=='__main__':preparar_zonas(TALLER/sys.argv[1])
