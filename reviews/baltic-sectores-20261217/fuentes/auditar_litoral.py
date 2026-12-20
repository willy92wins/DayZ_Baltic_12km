from arcos import *
def evaluar(H):
 with np.load(C/'zonacosta.npz')as r:todo,zona,nivel=r['sel'],r['zona'],r['agua']
 lista=[];calidad=[];lados=[]
 for i,cota in [(1,.75),(2,float(np.float32(1.425))),(3,float(np.float32(2.65))),(4,2.125)]:
  m=todo&(zona==i)
  lines,L=linea(H,cota,m)
  ans=[];length=0.
  for t in lines:
   u=(t[:-1]+t[1:])*.5
   dd=np.diff(t,axis=0);length+=np.sum(leng(dd)[m[celda(*u.T)]])
   if len(t)<3:continue
   n=unit(dd)
   ang=np.degrees(np.arccos(np.clip((n[1:]*n[:-1]).sum(1),-1,1)))
   entra=m[celda(*t[1:-1].T)]
   ans.extend(ang[entra])
   q=entra&(ang>=30)
   for j in np.flatnonzero(q):
    p=t[j+1]
    lista.append(dict(costa=i,xy=p,giro=ang[j],tramos=leng(dd[j:j+2])))
  puntos=np.vstack([equi(l,.64)for l in lines if len(l)>1]);puntos=puntos[m[celda(*puntos.T)]]
  d=np.abs(hidrografia().top(puntos,.75)-suelo(puntos,H))
  a=np.asarray(ans);calidad.append(dict(id=i,metros=length,giros=len(a),grados30=np.sum(a>30),grados45=np.sum(a>45),percentiles=np.percentile(a,[50,90,95,99,100]),muestras=len(d),error_maximo=d.max()))
 return dict(calidad=calidad,picos=sorted(lista,key=lambda v:-v['giro']))
if __name__=='__main__':
 for k in sys.argv[1:]:
  H=np.load(C/(k+'.npy'));d=evaluar(H)
  (D/(k+'_control.json')).write_bytes(enc(d));print(k,[(int(q['grados30']),int(q['grados45']),round(float(q['percentiles'][2]),1))for q in d['calidad']])
  for x in d['picos'][:12]:
   q=x['xy'];i,j=celda(*q);s=np.s_[i-1:i+2,j-1:j+2];print(x['costa'],q.round(1),round(x['giro']),x['tramos'].round(1),'hum',hum[s].sum(),'isla',campo['isla'][s].sum())
