from juntas51 import *
import rodar,rodarG
def full(L):
 root=L/'native/output'
 info=read(L/'compilados.json')
 for r in pieces():
  assert r['key']=='O-H'
  i=r['id'];fname=Path(model(i)).name
  item=od.ODOL.from_bytes((root/fname).read_bytes(),strict=True)
  prior=od.ODOL.from_bytes((D/'K2/native/output'/fname).read_bytes(),strict=True)
  a,b=item.lods[-3],prior.lods[-3]
  assert a.named_properties==b.named_properties and item.resolutions==prior.resolutions
  print(i,len(a.named_selections),len(b.named_selections))
 for which in ['rodadura','colision']:
  g=which=='colision'
  q=read(D/(which+('-K' if g else '-R2')+'.json'))
  for j,c in enumerate(sales):
   if c['k']=='O-H':
    q['rows'][j]=(rodarG if g else rodar).medir(c,root)
  q['wrp']=read(D/'K2/mundo.json')['despues']
  save(L/(which+'-L.json'),q)
if __name__=='__main__':full(D/sys.argv[1])
