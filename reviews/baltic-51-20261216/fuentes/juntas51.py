from doble51 import *
def verify(root):
 records=read(root/'fuentes.json')
 tagged=root/'native/output'
 log=(root/'native.log').read_text('latin1')
 warnings=[a for a in log.splitlines() if any(k in a.lower() for k in ('warn','error','invalid','wrong','cannot','failed','non-convex','missing','too many','zero size'))]
 print('log',len(log),len(warnings),warnings[:2])
 checked={};gaps=[]
@lru_cache(None)
def pave(i,tagged):
 path=tagged/Path(model(i)).name
 item=od.ODOL.from_bytes(path.read_bytes(),strict=True)if path.is_file()else odol(i)
 assert item.version==56 and not item.lod_errors
 assert np.max(abs(xyz(item.model_info.bounding_center)))<.0001
 hi,g,mm,rd=item.lods
 assert dict(g.named_properties)['class']=='road'
 assert len(mm.vertices)==4 and len(rd.faces)>0
 T=triangles(i,rd,lambda x:True)
 assert (np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])[:,1]>0).all()
 P=np.array([xyz(q)for q in mm.vertices])+pose(i)[3]
 return T,P,len(hi.faces),len(g.named_selections),rd.textures[0]
def check(root):
 verify(root);records=read(root/'fuentes.json');tagged=root/'native/output'
 out={};gaps=[]
 for r in pieces():
  i,k,start,end=r['id'],r['key'],r['a'],r['b']
  v=lines()[k];info=records[str(i)]
  file=tagged/Path(model(i)).name
  t,me,faces,ng,texture=pave(i,tagged)
  t0,m0,f0,g0,tx0=pave(i,D/'base')
  assert texture==tx0
  # The two original road chart nodes are kept, regardless of the changed banking.
  distances=[]
  for j,site in [(start,'b'),(end,'a')]:
   centre=np.r_[v['p'][j,0],v['y'][j],v['p'][j,1]]
   def anchor(p):return p[np.argsort(lens(p[:,::2]-centre[::2]))[:2]].mean(axis=0)
   assert max(abs(anchor(me)-anchor(m0)))<.00005 and max(abs(anchor(me)-centre))<.00075
   neighbor=[x for x in inv if x['key']==k and x[site]==j]
   if not neighbor:continue
   n=neighbor[0]['id'];tn,mn,*_=pave(n,tagged)
   assert np.max(abs(anchor(me)-anchor(mn)))<.00007
   width=v['width'][j]+[.88,.8,.68][v['cat']]
   def edge(a):
    p=a.reshape(-1,3)
    p=p[abs((p[:,::2]-centre[::2])@v['t'][j])<.001]
    q=np.unique(p,axis=0)
    d=(q[:,::2]-centre[::2])@v['n'][j]
    f=np.argsort(d)
    assert abs(d[f[0]]+width)<.00015 and abs(d[f[-1]]-width)<.00015
    return np.stack([np.interp(np.linspace(-width,width,65),d[f],z)for z in q[f].T],axis=1)
   g=float(np.max(abs(edge(t)-edge(tn))))
   assert g<.00013,(i,n,g)
   distances.append(g);gaps.append(g)
  out[str(i)]=dict(info,despues=sha(file),bordes_m=distances,triangulos_rodadura=len(t),triangulos_vista=faces,secciones=ng,textura=texture)
 assert len(out)==len(records)==4 and len(gaps)>=8
 print('compilados',len(out),'límites',len(gaps),'mm',max(gaps)*1000)
 save(root/'compilados.json',out)
if __name__=='__main__':check(D/sys.argv[1])
