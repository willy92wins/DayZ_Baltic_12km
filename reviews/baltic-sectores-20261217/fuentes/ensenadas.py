from corredores import *
from arcos import linea
def litoral_total(heights,solapa=None):
 with np.load(C/'zonacosta.npz')as r:todo,zona,nivel,dc=r['sel'],r['zona'],r['agua'],r['dc']
 salida=[];resul=[]
 for i,cota in [(1,.75),(2,float(np.float32(1.425))),(3,float(np.float32(2.65))),(4,2.125)]:
  mask=(zona==i)&(abs(dc)<14)
  lines,L=linea(heights,cota,mask)
  ll=[m for m in lines if len(m)>=3]
  xyz=np.vstack([m[1:-1]for m in ll])
  lengths=[leng(np.diff(m,axis=0))for m in ll]
  before=np.concatenate([v[:-1]for v in lengths])
  after=np.concatenate([v[1:]for v in lengths])
  change=np.vstack([np.diff(unit(np.diff(m,axis=0)),axis=0)for m in ll])
  ang=np.rad2deg(2*np.arcsin(np.clip(leng(change)*.5,0,1.)))
  agua0=hidrografia().top(xyz,.75)
  z=celda(*xyz.T)
  valid=(np.abs(agua0-cota)<.002)&mask[z]
  tapados=plano_agua('vista')[0].top(xyz)>cota-.1
  if solapa is not None:tapados|=solapa.top(xyz)>cota-.002
  valid&=~tapados
  g=ang[valid]
  total=(before+after)*.5
  cub=valid&todo[z]
  resul.append(dict(id=i,visible_m=total[valid].sum(),revisado_m=total[cub].sum(),giros=len(g),mayor30=np.sum(g>30),mayor45=np.sum(g>45),mayor60=np.sum(g>60),fuera30=np.sum(valid&~cub&(ang>30)),fuera45=np.sum(valid&~cub&(ang>45))))
  print(i,[round(float(v))for v in resul[-1].values()],flush=True)
  for j in np.flatnonzero(valid&(ang>30)):
   x,p=xyz[j];a,b=celda(x,p)
   s=np.s_[max(a-1,0):a+2,max(b-1,0):b+2]
   lim=[k for k in ('humedal','reserva','apoyos','navegable','isla','firme','tren') if campo[k][s].any()]
   if (vial[s]<9).any()or(tren[s]<9).any():lim.append('vía')
   if vigente()['respeto'][s].any():lim.append('arroyo')
   salida.append(dict(costa=i,cota=cota,xz=xyz[j],giro=ang[j],d=[before[j],after[j]],lim=lim,abierto=cub[j]))
 for k in ['humedal','reserva','apoyos','navegable','isla','firme','tren','vía','arroyo']:
  print(k,len([v for v in salida if k in v['lim']]),end=' ')
 print('libre',sum(not v['lim'] for v in salida))
 return dict(calidad=resul,picos=sorted(salida,key=lambda x:-x['giro']))
if __name__=='__main__':
 for k in sys.argv[1:]:
  q=litoral_total(np.load(C/(k+'.npy')))
  (D/(k+'_litoral.json')).write_bytes(enc(q))
