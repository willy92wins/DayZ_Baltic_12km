from acabar import *
import mundo as final
def chosenSA():
 from recodos import restrictions
 ids,protect,G,C=restrictions('SA')
 b=np.load(P/'SA3.npy')
 x=ids%2048*6
 for first,last in [(6024,6090),(5916,6144)]:
  h=b.copy()
  vals=h.ravel()[ids].astype(float)-grid.ravel()[ids]
  central=(x>=first)&(x<=last)
  vals[central]=np.minimum(0,vals[central])
  # Resolve only the lost cancellations at the dry roots and sheet margins.
  for it in range(30):
   gap=C-G@vals
   if gap.max()<.000002:break
   for j in np.flatnonzero(gap>.000001):
    a=G.indices[G.indptr[j]:G.indptr[j+1]];f=G.data[G.indptr[j]:G.indptr[j+1]]
    err=C[j]-vals[a]@f
    if err>0:
     negative=np.maximum(-vals[a],0.)
     vals[a]+=negative*min(1.,(err+.000003)/(negative@f))
  assert gap.max()<.000002
  h.flat[ids]=grid.ravel()[ids]+vals
  print('ajuste central',first,last,int(np.sum(h!=b)))
  log,w=gapsAll('SA',h,dbs)
  print('ancho previo',wetcheck('SA',initial('SA',0).intersection(initial('SA',1)),.6))
  if wetcheck('SA',w,.60) and all(accepted(row)for row in log):
   print('corredor util SA',first,last)
   return h,[first,last],log
 raise ValueError('continuidad Saba')
def accepted(r):
 return r['hoja']['n']==0 and r['pie']['n']==0 and r['raices']==0 and r['fuera']<.0000005
def land_support(g):
 out=[]
 t=terrain(grid,1428,1158,43)
 for i,polygon,f in read(P/'islas.json'):
  geom=shape(polygon)
  points=sh.get_coordinates(sh.intersection(sh.polygons(t[:,:,::2]),geom))
  a,b=suelo(grid,*points.T),suelo(g,*points.T)
  assert np.max(abs(a-b))<1e-8
  out.append(dict(id=i,vertices=len(points),cota_minima=b.min(),variacion_maxima=float(np.max(abs(a-b))),minimo_historico=f['target_m']))
 return out
def compare(g,k):
 r={}
 for a,b in [('antes',grid),('ahora',g)]:
  r[a]=mark(k,b,step=.05)
 return r
def prepare():
 sa,choice,controls=chosenSA()
 su=read(P/'pasos.json')
 assert all(r[2]for r in su['rocas'])
 assert all(accepted(b) for k in ['SU','Z1']for b in su['progreso'][k]['details'])
 assert all(accepted(b) for b in read(P/'LEok.json'))
 g=finalgrid()
 assert wetcheck('LE',river(dbs[0],'LE',np.load(P/'LEok.npy')).intersection(river(dbs[1],'LE',np.load(P/'LEok.npy'))),.6)
 for h in (sa,np.load(P/'LEok.npy')):
  assert not np.any((h!=grid)&(grid!=g))
  g[grid!=h]=h[grid!=h]
 ch=g!=grid
 i,j=np.nonzero(ch);pts=np.c_[j*6,12282-i*6]
 rec=dict()
 for k,(x,z,r) in win.items():
  group=(abs(pts-[x,z])<=r).all(1);m=ch.copy();m[i[~group],j[~group]]=False
  rec[k]=dict(nodos=int(m.sum()),subida=float((g-grid)[m].max(initial=0)),bajada=float((grid-g)[m].max(initial=0)),cruce_mascara={n:int(np.sum(m&f)) for n,f in fixed.items()})
  print(k,rec[k])
  if k!='SU':assert not (m&freeze).any()
  else:assert not np.any(m&(fixed['humedal']|fixed['firme']|fixed['reserva']|fixed['isla']|fixed['navegable']))
 assert int(ch.sum())==sum(x['nodos']for x in rec.values())
 grade=6*np.tan(np.deg2rad(35))
 stepped=(pisos(g)>grade)&(pisos(grid)<=grade)
 print('nuevas pendientes fuertes',stepped.sum())
 assert stepped.sum()==0
 land=land_support(g)
 for r in ['SA','LE']:
  rec[r]['angulos']=compare(g,r)
  print('aristas',r,rec[r]['angulos'])
 np.savez_compressed(P/'cambios.npz',nodo=np.flatnonzero(ch),antes=grid[ch],ahora=g[ch])
 np.save(P/'alturas_finales.npy',g)
 doc=dict(nodos=int(ch.sum()),zonas=rec,ancho_SA=choice,apoyo_real_isla=land,pendientes_nuevas_35=int(stepped.sum()),comprobacion=dict(SA=controls,LE=read(P/'LEok.json'),pasos=su),relieve_sha=hashlib.sha256(g.tobytes()).hexdigest())
 save(P/'resumen.json',doc)
 print('matriz lista',doc['nodos'],doc['relieve_sha'])
if __name__=='__main__':
 prepare()
 if 'construir' in sys.argv:final.build()
