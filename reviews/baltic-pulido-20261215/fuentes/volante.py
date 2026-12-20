from fundir import *
from pathlib import Path
from collections import Counter
import copy
H=P/'acabado';base=read(H/'agua/Baltic-Ribera.json')
M=P/'junta';current=base['modelos_leidos']
bridge=19400239;edge=16828130
ids=[edge,19395326,16828131,bridge]
def ground105(p):
 # Cota real de la cubierta vecina ya compilada en el paquete H.
 n='19399098'
 pack=(H/'agua'/src[0].name).read_bytes()
 t=tabla(pack)[1][Path(current[n]['modelo']).name]
 raw=pack[t.offset:t.offset+t.size];assert code(raw)==current[n]['despues']
 a=od.ODOL.from_bytes(raw,strict=True)
 tris=materialize(a,pose(int(n)),model(int(n)))['gravaV']
 return np.maximum(floor(p),lamina(tris,p))
def apron(h,off,fg):
 v=points(h)+off
 line=np.array([312,351,390,429])
 a=v[line]
 assert np.allclose(a[:,0],[11406.4414,11407.55664,11409.7832,11412.50781],atol=.002,rtol=0)
 factors=[np.linspace(0,1,int(np.ceil((r[0]-l[0])/.115))+1) for l,r in zip(a,a[1:])]
 top=np.vstack([u+(r-u)*q[:,None]for j,(u,r,q)in enumerate(zip(a,a[1:],factors))for q in [q if not j else q[1:]]])
 x,y,z=top.T
 d=np.linspace(0.,1.,11)[:,None]
 width=.89+.17*np.cos(4.5*x)+.12*np.sin(1.63*x)+.08*np.cos(7.84*x)
 X=x+0*d;Z=z-d*width
 p=np.stack([X,Z],axis=2).reshape(-1,2)
 assert lamina(localT('vista',11409,6766,9),p).max()<-1
 soil=ground105(p).reshape(X.shape)
 sill=soil[0]
 # La cara superior comparte su borde exacto con la malla original. La base
 # sólo continúa hacia la parte seca. Los tres extremos terminan enterrados.
 noise=.014*np.sin(4.3*X-3.1*Z)+.012*np.cos(7.83*X+5.4*Z)
 delta=y-sill
 w=fade(d)
 Y=soil+(1-w)*delta-w*.060+4*w*(1-w)*noise
 Y[0]=y
 assert max(Y[-1]-soil[-1])<-.05
 assert np.max((Y-soil)[:,[0,-1]])<.001
 assert np.max(Y-soil)<.13
 # Grava al pie y color de la terraza en la parte alta.
 uvmap={j.point_index:j.uv_sets[1]for f in fg for j in f.vertices}
 us,vs=np.array([uvmap[k]for k in line]).T
 A=np.interp(x,a[:,0],us);B=np.interp(x,a[:,0],vs)
 T=gridtri(X,Z,Y)
 ij=np.arange(X.size).reshape(X.shape)
 faces=np.vstack([np.stack([ij[:-1,:-1],ij[1:,:-1],ij[:-1,1:]],axis=2).reshape(-1,3),np.stack([ij[:-1,1:],ij[1:,:-1],ij[1:,1:]],axis=2).reshape(-1,3)])
 vertices=np.stack([X,Y,Z],axis=2).reshape(-1,3)
 uv=vertices[:,::2]/4.8-np.round(off[::2]/4.8);uv[:,1]*=-1
 k=fade((d*width+.07*np.sin(3.8*x)*d)/.46)
 uv1=np.stack([A*(1-k)+(.257+noise*.44)*k,B+.013*d],axis=2).reshape(-1,2)
 st31.add_mesh(h,vertices-off,faces,bed,rvname,uv=uv,uv1=uv1)
 return T,dict(altura_anterior_m=float(delta.max()),ancho_m=float(width.max()),cubierto_m=float(np.min(soil[-1]-Y[-1])),fuera_de_agua=True,caras=len(T))
