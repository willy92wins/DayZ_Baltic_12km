from arcenes import *
agua_alta=1.0;nominal=.75
def oceano():
 # Máscara local del golfo, grandes lagos y sus islas. El nivel de cada tesela se conserva.
 t=hidrografia()
 y=np.full(h.shape,.75,dtype='f')
 kk=np.flatnonzero(agua<45)
 for val in np.array_split(kk,18):
  q=nodos(val);y.ravel()[val]=t.top(q,nominal).astype('f')
 mojado=h<y-1.e-5
 crec=np.array([[1,0,0],[0,1,0],[0,0,1]])|ndi.generate_binary_structure(2,1)
 area,n=ndi.label(mojado,crec)
 size=np.bincount(area.ravel())[1:];grandes=np.flatnonzero(size>20000)+1
 mayor=area.copy();print(n,grandes,flush=True)
 g=np.zeros(h.shape,dtype=np.uint8)
 for j,pt in enumerate([[1700,9800],[11100,11800],[420,3750],[11900,630]],1):
  iy,ix=celda(*np.array(pt));lob=area[iy,ix]
  assert lob in grandes,(lob,j)
  g[area==lob]=j
  a=area==lob
  print(j,lob,float(np.count_nonzero(a))*36/1.e6,np.percentile(y[a],[0,15,50,85,100]),flush=True)
 np.savez_compressed(C/'litoral.npz',y=y,agua=g,wet=mojado)
def cerca_lago():
 with np.load(C/'litoral.npz')as r:
  total=r['y'];g=r['agua'];wet=r['wet']
 a,b=ndi.distance_transform_edt(g==0,return_indices=True)
 seco=ndi.distance_transform_edt(g>0)
 clave=g[tuple(b)]
 cerca=np.where(g>0,-seco+.5,a-.5)*6.
 nivel=total[tuple(b)]
 return total,g,wet,clave,cerca,nivel
def comprobar():
 y,g,wet,j,dc,nivel=cerca_lago()
 p=(~wet)&(dc<12)
 for code0 in (1,2,3,4):
  mask=j==code0
  coast=mask&p
  q=mask&(dc>=-9)&(dc<=9)
  fin=coast&(h<nivel+.01)&(nivel>y+.05)
  # Sólo contornos que realmente corta el terreno. Los lagos que terminan antes del terreno requieren lectura particular.
  valid=~(rv|hum|campo['navegable']|campo['apoyos']|(vial<18)|(tren<18))
  print(code0,'orilla',q.sum(),'elegible',(q&valid).sum(),'seca',coast.sum(),'niveles',fin.sum(),'variacion',np.percentile((h-nivel)[coast],[0,10,50,90,100]).round(3),'pendiente',np.percentile(pend[q],[50,95,100]).round(2))
if __name__=='__main__':
 if not (C/'litoral.npz').exists():oceano()
 comprobar()
