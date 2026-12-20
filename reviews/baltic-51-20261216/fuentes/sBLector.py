from sBTaller import *
import sMundo as fuerza
import superficie as lector
from sBLecho import prueba_rapida
@lru_cache(None)
def extract():
 fuerza.arranque()
 target=S/'baltic_trial.wrp'
 assert sha(target)==read(S/'mundo.json')['despues']
 h=target.open('rb').read(32<<20)
 parts=vv.world_sections(h,target.stat().st_size)[0]
 assert parts['names']==fuerza.nuevoCat and parts['count']==len(tab)
 return np.memmap(target,dtype=vv.DTYPE,mode='r',offset=parts['offset'],shape=(len(tab),))
@lru_cache(None)
def real(i):
 r=extract()[np.nonzero(ids==i)[0][0]]
 assert int(r['ids'])==i and fuerza.nuevoCat[r['model']]==nombre(i)
 v=r['matrix'].reshape(4,3).astype(float)
 assert np.array_equal(v[:3],np.eye(3)),i
 return v
def lados(i,l,tag):
 tex=lambda s:l.textures[s.texture_index].lower() if s.texture_index>=0 else ''
 fs=[f for s in l.sections if tag(tex(s)) for f in sel(l,s)]
 if not fs:return np.empty((0,3,3))
 v=np.array([xyz(q)for q in l.vertices])@real(i)[:3]+real(i)[3]
 return np.array([v[[f.vertex_indices[0],x,y]]for f in fs for x,y in pairwise(f.vertex_indices[1:])]).reshape(-1,3,3)
def legibles(i,o,rec,ma=None):
 kind=ma or rec['material']
 k=rec['sector'];l=o.lods[0]
 fs=[f for s in l.sections if s.material_index>=0 and l.materials[s.material_index].material_name.lower().replace('\\','/')==kind for f in sel(l,s)]
 idx=np.unique([j for f in fs for j in f.vertex_indices])
 assert len(idx),(i,kind)
 xyzs=np.array([xyz(q)for q in l.vertices])[idx]@real(i)[:3]+real(i)[3]
 u0,u1=[np.array(u.uv_data).reshape(-1,2)[idx]for u in l.uv_sets]
 a,b=uv(k,xyzs[:,::2],True)
 err0=float(np.max(abs(a-u0))*4.8)
 err1=float(np.max(abs(b-u1))*dim*mes(k)[2]/N)
 rec.update(lods=[len(l.faces)for l in o.lods],error_uv_m=[err0,err1],n_asignadas=len(fs))
 assert err0<.03 and err1*N/mes(k)[2]<.67,(err0,err1,i)
 assert len(fs)==rec['asignados']
def par(i,out=sb):
 p=read(out/f'reglas/{i}.json')
 assert p['modelo']==nombre(i) and p['antes']==code(data(model(i)))
 assert p['mlod']==sha(out/'project/tramos'/Path(nombre(i)).name)
 b=(out/'native/output'/Path(nombre(i)).name).read_bytes()
 ob=od.ODOL.from_bytes(b,strict=True)
 assert not ob.lod_errors and len(ob.lods)==4
 rest=float(np.max(abs(xyz(ob.model_info.bounding_center))))
 assert rest<.00004,(i,rest)
 if p['asignados']:
  assert pesos.replace('/','\\').encode()in b.lower()
  legibles(i,ob,p)
 plan=list(np.load(out/f'plan/{i}.npz').values())
 lo,mg,mem,rd=ob.lods
 actual=[lados(i,l,t)for l,t in [(lo,visual),(lo,lector.agua),(rd,car),(rd,pond)]]
 d=[simil(normalized(g),t)for g,t in zip(plan,actual)]
 gg=lados(i,mg,lambda t:True)
 t=actual[0]
 if min(d)<0. or max(d)>.00004 or len(gg)!=len(t)*8:print('atención',i,list(map(len,plan)),list(map(len,actual)),d,len(gg));return None
 q=min(incluido(t,gg),incluido(t[:,::-1],gg))if len(t)else 0.
 assert q<.00004
 p.update(despues=code(b),desfase_centro_m=rest,geometria_superior=q,caras_esperadas=list(map(len,plan)),caras_publicadas=list(map(len,actual)),distancias_m=d)
 save(out/f'verificadosODOL/{i}.json',p)
 f=out/f'geo/{i}.npz';f.parent.mkdir(exist_ok=True,parents=True)
 if not f.exists():np.savez(f,*actual)
 assert all(np.array_equal(a,b)for a,b in zip(np.load(f).values(),actual))
 return p
def desde(i,out=sb):
 f=out/f'geo/{i}.npz'
 if f.exists():return list(np.load(f).values())
 return todo(i)
def orillasb(n):
 part={i:desde(i)for i in nuevos[n]+orillas[n]}
 metr=prueba_rapida(n,part)
 b=nuevos[n];a=orillas[n]
 guard=defend(1409.,1126.,25.5)if n=='Z'else defend(3159.,4135.,35.)
 sh.prepare(guard)
 rec={'longitud':float(ruta(n)[1]),'vista':metr[0],'contacto':metr[2]}
 print('examen',n)
 for kind,idx,seq in [('grava',0,b),('agua',1,a),('contacto_lamina',3,a)]:
  t=np.vstack([part[i][idx]for i in seq])
  raw=np.stack([part[i][idx][0,0]for i in seq])
  bd=sh.polygons(t[:,:,::2])
  touching=sh.intersects(guard,bd);total=float(sh.intersection(bd[touching],guard).area)if False else float(np.sum(sh.area(sh.intersection(bd[touching],guard))))
  uni=sh.union_all(bd)
  print(kind,len(t),'reserva',touching.sum(),'m²',total,uni.geom_type,len(getattr(uni,'geoms',[])))
  out={'triangulos':len(t),'zonas':int(sum(touching)),'area_en_reserva':total,'union':uni.geom_type}
  if idx:
   assert uni.geom_type=='Polygon'and uni.is_valid and not uni.interiors
   pa={i:sh.union_all(sh.polygons(part[i][idx][:,:,::2]))for i in seq}
   juntas=[(i,j,float(sh.length(sh.intersection(pa[i].boundary,pa[j].boundary))),float(pa[i].intersection(pa[j]).area)) for i,j in pairwise(seq)]
   assert all(l>2.42 and v<1.e-6 for _,__,l,v in juntas)
   out.update(empalmes=juntas)
   # Todos los bordes exteriores, menos ambos puertos de conexión, deben entrar en tierra.
   suelo=np.vstack([residual(n,idx-1),*[part[i][idx-1]for i in b]])
   line=np.asarray(uni.exterior.coords)
   dist=sh.distance(sh.points(line),sh.Point(*ruta(n)[0](0.)))
   dd=sh.distance(sh.points(line),sh.Point(*ruta(n)[0](ruta(n)[1])))
   loc=line[(dist>3.1)&(dd>3.1)]
   loc=np.repeat(loc,1,axis=0)
   cover=np.maximum(alturas(*loc.T),calc(suelo,loc))-calc(t,loc)
   out.update(borde_oculto_min_m=float(cover.min()))
   print('tierra sobre canto (m)',round(cover.min(),4))
  rec[kind]=out
 return rec
def verifica():
 cambios()
 fs=sorted(int(p.stem)for p in (sb/'reglas').glob('*.json'))
 rep={}
 for i in fs:
  if (sb/f'verificadosODOL/{i}.json').is_file():r=read(sb/f'verificadosODOL/{i}.json')
  else:r=par(i)
  rep[str(i)]=r
 print('correctos',sum(v is not None for v in rep.values()),'de',len(rep))
 assert all(rep.values())and len(rep)==43
 res={n:orillasb(n)for n in ('L','Z')}
 save(sb/'resumen.json',res)
 save(sb/'comparado.json',rep)
if __name__=='__main__':verifica()
