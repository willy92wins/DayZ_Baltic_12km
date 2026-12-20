from orillas import *
def textures(l):
 return {l.textures[s.texture_index].lower()if s.texture_index>=0 else '-':len(sel(l,s))for s in l.sections}
def find():
 ids=set()
 for k,a,b,r in windows():ids.update(zones(a,b,r*.5))
 rows={}
 verify=collections.defaultdict(list)
 for i in sorted(ids):
  m=odol(i);l=m.lods[0];rd=m.lods[-1];g=m.lods[-3];p=pose(i)
  axis=bool(np.allclose(p[:3],np.eye(3)))
  t=textures(l);r=textures(rd)
  q=triangles(i,l,lambda t:True)
  if len(q)==0:q=triangles(i,rd,lambda t:True)
  if not len(q):continue
  lo=q.min((0,1));hi=q.max((0,1))
  kk=[k for k,x,z,width in windows()if np.all((hi[::2]>[x-width/2,z-width/2])&(lo[::2]<[x+width/2,z+width/2]))]
  if not kk:continue
  rows[str(i)]=dict(i=i,where=kk,name=model(i),edit=i in hcat,axis=axis,sha=code(data(model(i))),lo=lo.tolist(),hi=hi.tolist(),center=xyz(m.model_info.bounding_center).tolist(),faces=[len(l.faces)for l in m.lods],parts=len(g.named_selections),rd=r,v=t,geo=dict(g.named_properties))
  for j,tex in enumerate([t,r]):
   for text in tex:verify[j,text].append(i)
 print('total',len(rows))
 for (e,t),ii in verify.items():print(e,t,len(ii),ii[:3])
 save(D/'piezas51.json',rows)
if __name__=='__main__':find()
