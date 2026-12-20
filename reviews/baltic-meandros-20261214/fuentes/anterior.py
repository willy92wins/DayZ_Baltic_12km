from medidas import *
import curvas as study
extend()
g=np.load(P/'alturas_finales.npy')
db=dbcompiled(P/'cauces')[0][1]
compare={}
for k in ('LE','SA'):
 out=compare[k]={}
 for name,h,w in [('antes',grid,dbs[1]),('despues',g,db)]:
  out[name]=study.mark(k,h,w,.05)
  print(k,name,out[name])
 idx=np.where(g!=grid);x=idx[1]*6;z=12282-idx[0]*6
 out['nodos']=int(np.sum((x<5800) if k=='LE' else(x>5800)))
for k,xx in [('LE',[[5667.5,5372.2],[5676,5372.4],[5680.2,5370.3]]),('Z1',[[1426.3,1158],[1428,1159.4],[1425.4,1155.0]]),('SU',[[8412,7576.]])]:
 r=compare.setdefault(k,{})
 r['limites']=[]
 for x,z in xx:
  d=[s for s,p in fixed.items() if p[where(x,z)]]
  r['limites'].append([x,z,d])
  print(k,x,z,d)
save(P/'comparativa6.json',compare)
