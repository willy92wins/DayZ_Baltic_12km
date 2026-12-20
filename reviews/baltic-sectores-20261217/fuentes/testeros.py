from revestir_via import *
via=D/'via1';primero=read(via/'obra.json')['objetos']
def inventario():
 rows=read(F/'via01/objetos.json')
 L={k:max(int(p['end'])for p in rows if p['line']==k)for k in sorted({p['line']for p in rows})}
 out={}
 with np.load(F/'alineacion.npz')as a:
  for k,n in L.items():
   ss=a[k+'_steel']if k+'_steel'in a.files else np.zeros(n+1,bool)
   assert len(ss)==n+1
   t=ss[:-1]&ss[1:]
   for p in (v for v in rows if v['line']==k):
    l,r=p['start'],p['end'];cortes=[]
    for j in range(l,r):
     if t[j]:continue
     if (j==0 and k!='Vuelta') or (j>0 and t[j-1]):cortes.append((j,-1))
     if (j==n-1 and k!='Vuelta') or (j<n-1 and t[j+1]):cortes.append((j+1,1))
    if cortes:out[p['name']+'.p3d']=dict(p,extremos=cortes,fin=n)
 return out
def vertex(lod,f):return np.array([lod.points[q.point_index].coords for q in f.vertices])
def cara(f,p):
 # Las cuatro esquinas de una tapa de balasto, agrupadas como dos pares verticales.
 if len(p)!=4 or f.texture!=ff.CON:return False
 s=p[p[:,1].argsort()]
 return abs(np.linalg.norm(s[2]-s[3])-4.44)<.001 and np.linalg.norm(s[0]-s[1])>4.43 and np.max(np.min(leng(s[None,:2,::2]-s[2:,None,::2]),1))<.0002
def remates(lod):
 q=[(f,vertex(lod,f))for f in lod.faces if f.texture==ff.CON and len(f.vertices)==4]
 tapas=[(f,p)for f,p in q if cara(f,p)]
 g=[vertex(lod,f)for f in lod.faces if f.texture in (ff.GRAVEL,ff.CON)]
 def key(p):return tuple(p)
 a=Counter((key(x),key(y))for poly in g for x,y in pairwise([*poly,poly[0]]))
 def cuantos(x,y):return a[key(x),key(y)]+a[key(y),key(x)]
 r=[]
 for f,p in tapas:
  u=p[p[:,1].argsort()][-2:];low=p[p[:,1].argsort()][:2]
  c=(u[0]+u[1])*.5
  lados=[]
  for high in u:
   bottom=low[np.argmin(leng(low[:,::2]-high[::2]))]
   expected=high+unit(high-c)*.66-ff.UP*.52
   matches={tuple(x)for g1 in g if np.min(leng(g1-high))<.00002 for x in g1 if leng(x-expected)<.00025}
   assert len(matches)==1,(matches,high,expected)
   ankle=np.array(matches.pop())
   t=[high,ankle,bottom]
   edge=[cuantos(x,y) for x,y in pairwise(t+[high])]
   assert edge==[1,1,1],(edge,t)
   dirs=[a[key(x),key(y)]for x,y in pairwise(t+[high])]
   if dirs[0]==1:t=t[::-1]
   assert len(set(dirs))==1,(t,dirs)
   lados.append(np.array(t))
  r.append((c,lados))
 return r
def ruta(n):
 path=world+'/rail/'+n
 if n in primero: dirs=(via/'project/rail'/n,via/'native/output'/n)
 else: dirs=(F/'via01/project'/path,F/'via01/native/output'/n)
 return path,dirs
def barrido():
 reg={};sin=[];h0=np.load(C/'hv.npy')
 for n,p in inventario().items():
  name,(m,d)=ruta(n);a=m.read_bytes();doc=ff.py.P3D(io.BytesIO(a))
  b=code(recurso(name));previo=sha(d)
  if n in primero:assert primero[n]['mlod']==code(a) and primero[n]['actual']==previo and primero[n]['anterior']==b
  elif previo!=b:sin.append((n,b,previo))
  lis=[remates(l)for l in doc.lods[:3]]
  assert all(len(q)==len(p['extremos'])for q in lis),(n,p['extremos'],[len(q)for q in lis])
  reg[n]=[]
  for idx,(c,lados)in enumerate(lis[0]):
   assert all(np.array_equal(lados,k[idx][1])for k in lis)
   tri=np.array(lados)+p['origin']
   dz=tri[:,:,1]-suelo(tri.reshape(-1,3)[:,::2],h0).reshape(2,3)
   reg[n].append(dict(pos=c+p['origin'],traza=p['line'],corte=p['extremos'][idx],puente=p['extremos'][idx][0]not in(0,p['fin']),cantos=tri,alturas=dz))
 print('modelos',len(reg),'tapas',sum(map(len,reg.values())),'anteriores no originales',sin,flush=True)
 a=[r for v in reg.values()for r in v]
 print('cabeceras',sum(not r['puente']for r in a),'uniones',sum(r['puente']for r in a),'descubiertas',sum(r['alturas'].max()>.02 for r in a))
 print('Moskovski',reg['blt_01_0023.p3d'])
 save(D/'testeros.json',dict(tapas=reg,diferencias=sin))
if __name__=='__main__':barrido()
