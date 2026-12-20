from aletas import *
def grupos_lote():
 for n,row in reg.items():
  if not n.startswith('jct_'):continue
  q=[v for v in arr if v['tipo']=='boca-cal'and arr[v['otros']]['nombre']==n]
  if not q:continue
  # Cada borde de una boca tiene un vecino en el anillo del P3D y otro en la misma calzada. Reconstruir en el sentido de las agujas del reloj.
  tri=anillo(n);polys=[a[a[:,1].argsort()[1:]]for a in tri if np.count_nonzero(a[:,1]>a[:,1].max()-.0001)==2]
  base={tuple(arr[z['otros']]['p'][0]):z for z in q};edges=defaultdict(list)
  for a,b in polys:
   edges[tuple(a)].append(tuple(b));edges[tuple(b)].append(tuple(a))
  assert {p for p,ls in edges.items()if len(ls)==1}==set(base)
  cupo=set();trazas=[]
  for p0,t in base.items():
   if p0 in cupo:continue
   p=[p0,edges[p0][0]]
   while p[-1]not in base:
    v,=[a for a in edges[p[-1]]if a!=p[-2]]
    assert v not in p;p.append(v)
   v=base[p[-1]]
   assert t['orientacion']==-v['orientacion'],(n,t,v)
   cupo.update([p0,p[-1]])
   trazas.append((np.array(p),t,v))
  assert sum(len(a)-1 for a,b,c in trazas)==len(polys)
  yield n,trazas
def orientar(p):
 t=unit(np.diff(p[:,::2],axis=0))
 return unit(t[:-1]+t[1:])
def estudiar():
 kk=[];niv=[];data=[];aa=[]
 for n,gr in grupos_lote():
  for p,a,b in gr:
   q=p[:,::2];d=unit(np.diff(q,axis=0));s=cum(q)
   nr=unit((np.array(a['p'][0])-p[0])[::2])
   sig=np.sign(cruza(d[0],nr))
   vec=sig*perp(orientar(p))
   st=np.vstack([nr,vec,unit((np.array(b['p'][0])-p[-1])[::2])])
   u=cruza(d,st[:-1])*sig;v=cruza(d,st[1:])*sig
   x=q+st*1.1;idx=sh.LineString(x).is_simple
   kk.append((len(p),s[-1],min(np.diff(s)),min(u.min(),v.min()),np.min(np.sum(np.diff(x,axis=0)*d,axis=1)),int(idx),leng(p[0]-p[-1])))
   if not idx or kk[-1][4]<=0 or kk[-1][3]<.70:data.append([n,len(q),np.round(kk[-1][3:5],2),np.round(q-q[0],1).tolist()[:6]])
   niv.extend((p[:,1]-suelo(q,tfin)).tolist())
   aa.append((n,float(s[-1])))
 print('tramos',len(kk),len(niv),'rango',np.round(np.percentile(kk,[0,50,100],axis=0),3))
 print(np.percentile(niv,[0,50,99,100]),len(data),data[:5])
 print('cortos',sorted(aa,key=lambda u:u[1])[:4])
if __name__=='__main__':estudiar()
