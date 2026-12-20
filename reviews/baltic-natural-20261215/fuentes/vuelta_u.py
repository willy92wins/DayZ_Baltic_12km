from control_s import *
import paquete_s,relieve_s,shutil
def base(r):
 old=D/'paisaje';r.mkdir(exist_ok=True)
 cert=read(old/'terreno.json')
 for n in ('baltic_trial.wrp','terreno.json','descenso.json'):
  f=r/n
  if not f.exists():f.hardlink_to(old/n)
  assert f.samefile(old/n)
 assert sha(r/'baltic_trial.wrp')==cert['wrp']
def verificar(r,series):
 base(r); poner();dec=catalog(*series)
 assert set(dec)=={int(k)for k in read(D/'paisaje/grupo.json')}
 antes=read(D/'paisaje/grupo.json')
 changed=[i for i in dec if dec[i]['compiled']!=antes[str(i)]['compiled']]
 print('frente a S',changed)
 # Binarize puede variar la representación binaria de modelos con fuentes idénticas.
 for i in set(changed)-{16830419,16828130,vat[0]}:
  previo=antes[str(i)]
  assert dec[i]['sha']==previo['sha']
  a1=objnew(i,dec[i]);b1=objnew(i,previo)
  for k in ('vista','agua','grava','gravaV'):assert np.array_equal(a1[k],b1[k]),(i,k)
 assert {i for i in dec if dec[i]['sha']!=antes[str(i)]['sha']}=={16830419,16828130,vat[0]}
 save(r/'grupo.json',dec)
 resultados={}
 for tag,cx,cz,ix in [('entrada',11400.52,6772.47,[19399098,16828130]+vat[:3]),('arroyo',3470.08,3038.55,[16830418,16830419])]:
  obs=[objnew(i,dec[i])if i in dec else obR(i)for i in ix]
  if tag=='entrada':x,z=np.meshgrid(np.arange(cx-2.2,cx+2.6,.02),np.arange(cz-1.11,cz+1.4,.02))
  else:x,z=np.meshgrid(np.arange(cx-.19,cx+.72,.01),np.arange(cz-.66,cz+.99,.01))
  q=np.c_[x.ravel(),z.ravel()]
  for k,g in [('vista','gravaV'),('agua','grava')]:
   d=lamina(multi(obs,k),q)-np.maximum(lamina(multi(obs,g),q),suelo1(q))
   print(tag,k,'rebose',int((d>.001).sum()),'max',d.max(),q[d.argmax()])
   resultados[tag+'_'+k]=dict(aflora=int((d>.001).sum()),puntos=len(q),maximo=float(d.max()))
 save(r/'vetas.json',resultados)
 assert max(s['aflora']for s in resultados.values())==0
if __name__=='__main__':verificar(D/sys.argv[1],sys.argv[2:])
