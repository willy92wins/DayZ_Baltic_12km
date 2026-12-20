from aporte import *
import tallerX as taller
import aporte
import cotejoX
YROOT=D/'Y'
# Sectores acotados por la geometría y por las tres proyecciones de la confluencia.
# En el Kureya la diagonal que se veía desde la otra orilla seguía X+Z=7120.
def abrir():
 nuevo={
 'Union':(16830688,'ZB',.075,[(1430.63,1151.07,1.58,2.00,-.38),(1430.12,1148.88,1.75,2.61,-.16),(1429.67,1147.,1.43,2.68,.19),(1429.37,1145.31,1.44,2.28,-.38),(1429.47,1143.38,.74,1.43,.22)]),
 'Lado':(16830688,'ZHEL',.075,[(1424.43,1154.02,1.04,1.40,-.24),(1425.27,1152.57,.98,1.58,-.32),(1425.96,1150.66,1.41,2.04,.22),(1426.14,1149.65,1.33,1.89,.29),(1426.52,1147.79,1.01,1.92,.17)]),
 'Fondo':(16831524,'TI',.075,[(11275.54,6562.51,1.37,1.18,.27),(11276.03,6562.76,.86,1.11,.05),(11275.65,6561.96,.79,.61,-.09)]),
 'Curva':(16831525,'TI',.075,[(11281.73,6562.32,1.28,.97,-.12),(11281.9,6561.45,.95,1.37,-.29)]),
 'Terraza':(16826258,'KUREYA',.12,[(5877.62,1242.49,1.55,1.14,-.67),(5879.53,1240.64,2.52,1.17,-.87),(5881.49,1238.62,1.47,1.32,-.86)]),
 'Abanico':(16826259,'KUREYA',.12,[(5883.91,1236.26,1.87,1.32,-.65),(5885.68,1234.19,2.19,1.05,-1.23),(5886.03,1233.11,1.28,1.05,-.56)])}
 parches.update(nuevo)
 focos.clear()
 focos.update({k:[i for i,v in parches.items()if v[0]==k]for k in sorted({s[0]for s in parches.values()})})
 taller.grupos.update(
 Union=[(1430.23,1149.44,.52,1.39,10),(1430.58,1150.78,.57,.79,9),(1429.88,1147.02,.52,.76,9),(1430.11,1144.56,.64,1.07,8)],
 Lado=[(1425.71,1150.03,.68,1.09,12),(1424.53,1153.44,.71,1.04,10),(1426.01,1148.01,.42,.71,4)],
 Fondo=[],Curva=[(11281.68,6561.76,.75,.73,10),(11282.43,6561.78,.71,.33,5)],
 Terraza=[(5877.49,1242.78,1.03,.82,8),(5879.9,1240.50,.52,1.09,13),(5878.73,1241.47,.67,1.03,9),(5881.51,1238.63,.67,.85,14)],
 Abanico=[(5883.57,1236.53,1.02,1.09,15),(5885.62,1234.51,.71,1.26,14),(5886.5,1232.72,.59,.78,8)])
 return nuevo
ajustes=abrir()
antigua=aporte.costra
def sobre(n,resguardo=.00147,ajustar=False):
 if n not in ajustes:return antigua(n)
 i,tag,step,parts=parches[n]
 d=conjunto(n)
 xx=[a for a,b,*_ in parts];zz=[b for a,b,*_ in parts]
 pad=max(max(r[2:4])for r in parts)+.34
 a=np.arange(np.floor((min(xx)-pad)/step),np.ceil((max(xx)+pad)/step)+1)*step
 b=np.arange(np.floor((min(zz)-pad)/step),np.ceil((max(zz)+pad)/step)+1)*step
 X,Z=np.meshgrid(a,b[::-1]);Y=alturas(X,Z)
 assert abs(6./step-round(6./step))<1e-8
 m=region(n,X,Z)
 if n=='Terraza':m=np.minimum(m,(4644.53-X+Z)/.86)
 if n=='Abanico':m=np.minimum(m,(X-Z-4644.95)/.83)
 s,t=oleos(X,Z)
 # Superficie estática a los lados de la lámina. Ambas caras se entierran al tocarla.
 # En cada triángulo plano la distancia firmada al agua se interpola linealmente.
 # Conservar una banda inferior al centímetro en lugar de dejar grava clara entre las dos.
 top=tomar(d,'h',X,Z)
 W=tomar(d,'w',X,Z)
 dw=np.clip(W-Y,-.095,.095)
 if ajustar:
  # Sobre un cambio de pendiente se separan ligeramente los dos remates.
  # Estimar la curvatura de la lámina real en ambas diagonales y en los ejes.
  curv=np.maximum.reduce([abs(np.roll(W,(u,v),(0,1))+np.roll(W,(-u,-v),(0,1))-2*W)for u,v in [(0,1),(1,0),(1,1),(1,-1)]])
  resguardo=resguardo+np.minimum(.00103,.16*ndi.maximum_filter(curv,size=3))
 offset=(.025+.0037*s+.0026*t)*fade((m+.084)/.196)-.0085
 offset=np.where(top-Y<.061,offset,-.011)
 r=np.arange(X.size).reshape(X.shape)[:-1,:-1].ravel()
 N=X.shape[1];t=np.vstack([np.c_[r,r+1,r+1+N],np.c_[r,r+1+N,r+N]])
 gps=[];ids0=[]
 for sign in (-1,1):
  lower=np.minimum(offset,sign*.46*dw-resguardo)
  tri=t[np.max(lower.ravel()[t],axis=1)>0.]
  if not len(tri):continue
  p,idx=np.unique(tri.ravel(),return_inverse=True)
  g=np.c_[X.ravel()[p],(Y+lower).ravel()[p],Z.ravel()[p]]
  idx=idx.reshape(-1,3)
  e=np.sort(np.vstack((idx[:,[0,1]],idx[:,[0,2]],idx[:,[1,2]])),axis=1)
  j,c=np.unique(e,axis=0,return_counts=True)
  assert c.max()==2 and lower.ravel()[p[np.unique(j[c==1])]].max()<=0.
  ids0.append(idx+sum(len(v)for v in gps));gps.append(g)
 g=np.vstack(gps);idx=np.vstack(ids0)
 test=g[idx].mean(1);y0=alturas(*test[:,::2].T)
 assert np.max(test[:,1]-y0)<.024 and np.min(test[:,1]-y0)>-.047
 return g,idx
aporte.costra=sobre
def ensaya(n):
 i,tag,step,parts=parches[n]
 g,ix=sobre(n);uv(tag,g[:,::2])
 with zipfile.ZipFile(archive)as f:
  with f.open('mlod/'+model(i))as src:
   src.read(12);a=py.LOD(src)
   q=points(a)+pose(i)[3]
   margen=np.minimum(g.min(0)-q.min(0),q.max(0)-g.max(0))
   print(n,len(g),len(ix),'margen',margen.round(3),flush=True)
   assert min(margen)>0
 del q,a
 conjunto.cache_clear();gc.collect()
 return cotejoX.control(n,g[ix])
if __name__=='__main__':
 for n in sys.argv[1:]or ajustes:ensaya(n)
