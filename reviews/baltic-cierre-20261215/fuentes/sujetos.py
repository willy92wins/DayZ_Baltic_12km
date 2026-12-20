from piezas import *
info=read(V/'mundo04/modelos.json')
d={int(m['ids']):m for m in fijos}
for b in info:
 m=d[b['id']];tr=m['matrix'].reshape(4,3);q=names[m['model']]
 assert q.endswith('/'+b['name']+'.p3d')and np.array_equal(tr[:3],np.eye(3)) and np.max(np.abs(tr[3]-b['origin']))<.001 and hashlib.sha256(data(q)).hexdigest()==b['odol']
assert len(info)==1205
w=sh.box(2050,5362.5,2062.5,5400)
def shape(x):
 a=sh.polygons(x[:,:,::2]);sel=sh.intersects(a,w)&(sh.area(a)>1e-8)
 assert sel.sum()==32 and abs(x[sel,:,1]-2.45).max()<.0001
 return sh.union_all(a[sel]).intersection(w)
a=shape(np.load(P/'real.npz')['agua']);b=shape(np.load(V.parent/'geo-pliussa13/contacto-cruces.npy'));delta=a.symmetric_difference(b).area
assert delta==0 and a.area==396.75
assert np.max(abs((np.load(P/'terrenoT.npy')-np.load(V/'suelo.npy'))[1146:1158,340:346]))==0
wrp=sha(P/'obra04/certified.wrp')
assert wrp==read(P/'obra04/relectura.json')['wrp']
save(P/'soportes15.json',dict(wrp=wrp,modelos_y_poses=len(info),inventario=sha(V/'mundo04/modelos.json'),pliussa_agua_m2=a.area,diferencia_m2=delta,triangulos=32,alturas_sin_cambios=True,terreno=sha(P/'terrenoT.npy')))
