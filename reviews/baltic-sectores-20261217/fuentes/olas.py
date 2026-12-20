from ribazos import *
from arcos import medir
def zonas():
 with np.load(C/'zonacosta.npz')as r:todo,zona,nivel,dc=r['sel'],r['zona'],r['agua'],r['dc']
 with np.load(C/'litoral.npz')as f:real=f['y'];g=f['agua'];wet=f['wet']
 mask=(zona==1)&(abs(dc)<18)&(real==.75)
 return mask,dc
def piezas(t,a):
 # Conectividad binaria exacta NW-SE a nivel constante en el terreno nativo.
 estructura=np.array([[1,1,0],[1,1,1],[0,1,1]])
 def stats(r):
  zona,c=ndi.label(r,estructura);tot=np.bincount(zona.ravel())[1:];return [c,int((tot<7).sum()),int((tot<20).sum()),int(tot.max()),int(tot.sum())]
 return [stats(t<a),stats(t>=a)]
def ola(t):
 sel,dc=zonas();out=[]
 for y in [.65,.70,.75,.80,.85]:
  ori=medir(t,y,sel,sel);stat=piezas(t,y)
  giros=[];peqs=[]
  for p in linea(t,y,sel)[0]:
   if len(p)<3:continue
   v=unit(np.diff(p,axis=0))
   z=np.rad2deg(np.arccos(np.clip(np.sum(v[1:]*v[:-1],1),-1,1)))
   giros.extend(z[sel[celda(*p[1:-1].T)]])
   if cum(p)[-1]<18:peqs.append(cum(p)[-1])
  giros=np.asarray(giros)
  q=[len(giros),int((giros>30).sum()),int((giros>60).sum()),len(peqs)]
  print(y,q,[r[0]for r in stat],ori['angulos'][[2,3,4]].round(2).tolist(),ori['mas30'],flush=True)
  out.append(dict(nivel=y,estadisticas=ori,componentes=stat,codos=q))
 return out
if __name__=='__main__':
 for k in sys.argv[1:]:
  print(k,flush=True);q=ola(np.load(C/(k+'.npy')));(D/(k+'_olas.json')).write_bytes(enc(q))
