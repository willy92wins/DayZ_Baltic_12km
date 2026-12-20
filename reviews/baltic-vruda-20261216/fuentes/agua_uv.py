from contraste import *
def verify(letter):
 out={}
 for i in [19395290,19395291,16829719]:
  a=source(i).read_bytes();l,tail=first(a)
  src=np.array([v.uv for f in l.faces if agua(f.texture.lower())for v in f.vertices])
  assert len(src)>0
  def delta(b):
   o=od.ODOL.from_bytes(b,strict=True).lods[0]
   idx=[j for s in o.sections if agua(o.textures[s.texture_index])for f in sel(o,s)for j in f.vertex_indices]
   p=np.array(o.uv_sets[0].uv_data).reshape(-1,2)[idx]
   assert p.shape==src.shape
   q=np.sort(src,axis=0)-np.sort(p,axis=0)
   return dict(maximo=np.max(abs(q),axis=0).tolist(),medio=np.mean(abs(q),axis=0).tolist())
  previo=delta(data(model(i)))
  actual=delta((D/letter/'native/output'/Path(model(i)).name).read_bytes())
  assert actual['maximo'][1]<=previo['maximo'][1]
  out[str(i)]=dict(antes=previo,ahora=actual)
  print(i,previo['maximo'],actual['maximo'])
 save(D/letter/'agua_uv.json',out)
if __name__=='__main__':verify(sys.argv[1])
