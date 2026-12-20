from autor_final import *
def digest(b):return hashlib.sha256(b).hexdigest()
def cruzar(info,src,new,dst,goal):
 assert len(dst)==len(src) and len(new['names'])==len(info['names'])
 start=src['ids'].min()
 index=np.full(int(src['ids'].max()-start+1),-1,dtype='i4')
 index[dst['ids']-start]=np.arange(len(dst))
 hit=index[src['ids']-start]
 assert (hit>=0).all() and np.array_equal(dst['ids'][hit],src['ids'])
 newmap={n:i for i,n in enumerate(new['names'])}
 remap=np.array([newmap[n]for n in info['names']])
 assert np.array_equal(dst['model'][hit],remap[src['model']])
 for key in ['shape','reserved']:assert np.array_equal(dst[key][hit],src[key])
 errors=abs(dst['matrix'][hit]-goal)
 return hit,errors.max(0),np.flatnonzero(errors.max(1)>0)
def sellar(root):
 act=read(root/'native/result.json')
 srcfile=Path(act['wrp']);assert sha(srcfile)==act['sha256']
 a,m,r0,p0,j0=rawscene(live,catalogo)
 b,n,r1,p1,j1=rawscene(srcfile,catalogo)
 g=np.load(root.parent/'suelo_norte.npy')
 assert sha(root.parent/'alturas_finales.npy')==read(root/'autor.json')['origen'] and np.array_equal(g,b['heights'])
 v,q,note=plantas(g,m,a)
 hit,err,changed=cruzar(a,m,b,n,v)
 cls0,end0=classes(r0,p0);cls1,end1=classes(r1,p1)
 print('lectura nativa',len(cls0),len(cls1),'ajustes',err.round(8),'poses',len(changed))
 assert err[:9].max()<1.e-6 and err[10]<.00002 and (err[[9,11]]==0).all()
 assert len(cls0)==7437 and len(cls1)==5445 and not Counter(cls1)-Counter(cls0)
 assert all(u[1].startswith('baltic_stream_pilot')for u in (Counter(cls0)-Counter(cls1)))
 assert a['materials']==b['materials']
 oldroad=r0[j0:a['offset']]
 assert len(parse(oldroad))==2792 and struct.unpack_from('<I',r0,j0-4)[0]==len(oldroad)
 assert struct.unpack_from('<I',r1,j1-4)[0]==b['offset']-j1
 # Native model slots are local to the header. Check a bijection by path
 # and all placements by persistent ID (cruzar), just as in viales/expedir.py.
 assert len(set(b['names']))==len(b['names'])==len(a['names'])==len(catalogo)
 assert Counter(a['names'])==Counter(b['names'])==Counter(catalogo)
 slots=sum(x!=y for x,y in zip(a['names'],b['names']))
 print('modelos',len(catalogo),'índices reasignados',slots)
 assert len(np.unique(m['ids']))==len(m)==len(np.unique(n['ids']))
 header=r1[:p1]+r0[p0:end0]+r1[end1:j1-4]+r0[j0-4:a['offset']]
 target=root/'certified.wrp'
 with srcfile.open('rb') as old,target.open('xb') as f:
  f.write(header);old.seek(b['offset'])
  entries=bytearray(old.read(len(n)*64))
  records=np.frombuffer(entries,dtype=vv.DTYPE)
  records['matrix'][hit[changed]]=v[changed]
  f.write(entries);shutil.copyfileobj(old,f,2**20)
 print('resultado',sha(target))
 z,dst,r2,p2,j2=rawscene(target,catalogo)
 assert np.array_equal(z['heights'],g)
 assert classes(r2,p2)[0]==cls0 and r2[j2:z['offset']]==oldroad
 _,err2,changed2=cruzar(a,m,z,dst,v);assert not len(changed2)
 assert z['materials']==a['materials'] and z['names']==b['names'] and np.array_equal(n['model'],dst['model'])
 assert z['offset']==len(header) and z['max_id']==a['max_id']
 full=vv.layout(r2,target.stat().st_size)
 assert len(full['roads']['roads'])==2792 and len(full['roads']['classes'])==7437
 note=dict(indices_reordenados=slots,catalogo_sha256=vv.LARGE_MODEL_INVENTORIES[len(catalogo)],id_y_modelo_verificados=len(dst),wrp=sha(target),native=act['sha256'],origen=sha(live),objetos=len(dst),materiales=len(z['materials']),clases=len(cls0),modelos=len(z['names']),viales=len(parse(oldroad)),hash_viales=digest(oldroad),hash_clases=digest(r0[p0:end0]),altura_sha=digest(g.tobytes()),fallos_pose=len(changed2),error_pose=err2,redondeos_corregidos=len(changed),vegetacion=note)
 save(root/'relectura.json',note);print('relectura',len(dst),'objetos, error final',err2.max())
if __name__=='__main__':sellar(P/sys.argv[1])

