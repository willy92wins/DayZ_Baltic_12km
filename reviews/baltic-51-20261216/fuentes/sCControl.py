from sAcabado import *
from sBLector import par,normalized,simil,lados
from sBLector import *
from sAcabado import out
def boca(i,out=sb):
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
 old=(root/'native/output'/Path(nombre(i)).name).read_bytes()
 assert code(old)==read(root/'comparado.json')[str(i)]['despues']
 original=od.ODOL.from_bytes(old,strict=True)
 viejas=lados(i,original.lods[1],lambda t:True)
 assert len(viejas)==4316 and incluido(viejas,gg)==0.
 p['antiguas']=len(viejas)
 t=aporte(i)
 if min(d)<0. or max(d)>.00004 or len(gg)!=len(t)*8+len(viejas):print('atención',i,list(map(len,plan)),list(map(len,actual)),d,len(gg));return None
 t=normalized(t)
 q=min(incluido(t,gg),incluido(t[:,::-1],gg))if len(t)else 0.
 assert q<.00004
 p.update(despues=code(b),desfase_centro_m=rest,geometria_superior=q,caras_esperadas=list(map(len,plan)),caras_publicadas=list(map(len,actual)),distancias_m=d)
 save(out/f'verificadosODOL/{i}.json',p)
 f=out/f'geo/{i}.npz';f.parent.mkdir(exist_ok=True,parents=True)
 if not f.exists():np.savez(f,*actual)
 assert all(np.array_equal(a,b)for a,b in zip(np.load(f).values(),actual))
 return p
def pruebas():
 cambios()
 res={}
 for kk in assets:
  i=int(kk);f=out/f'verificadosODOL/{i}.json'
  rec=read(f) if f.exists()else (boca if i==16817686 else par)(i,out)
  if rec is None:continue
  assert rec['despues']==sha(out/'native/output'/Path(nombre(i)).name)
  geo=list(np.load(out/f'geo/{i}.npz').values());plan=viva(i)
  assert all(simil(normalized(t),b)<.00004 and len(t)==len(b)for t,b in zip(plan,geo))
  v=prev(i)
  same=[simil(v[j],geo[j])for j in (1,3)]
  if min(same)<0 or max(same)>.00004:print('orden en agua',i,same);continue
  rec.update(diferencia_agua_m=same,colineales_omitidos=assets[kk]['n']-len(aporte(i)))
  res[kk]=rec
  gc.collect()
 print('releídos',len(res),'sobre',len(assets))
 assert len(res)==len(assets)
 print('error máximo de agua',max(max(r['diferencia_agua_m'])for r in res.values()),'otras caras',max(max(r['distancias_m'])for r in res.values()))
 print('hierba',sum(r['hierba']for r in res.values()),'grava',sum(r['nuevos'] for r in res.values()))
 save(out/'comparado.json',res)
if __name__=='__main__':pruebas()
