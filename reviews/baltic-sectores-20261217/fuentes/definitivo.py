from replantar import *
from reparto_fino import resolver
def terreno_final():return np.load(C/'hr.npy')
def nuevas():
 return {k:np.asarray(p)for k,p in read(D/'ramales.json')['caminos'].items()}
def red_final():return {**red(),**nuevas()}
def mirar(lista):
 pos=xz.astype(float);r=np.array([v['ix']for v in lista]);pos[r]=np.array([v['pos']for v in lista])
 cs=nuevas();gr=grupo_lineas(cs.values());pp=np.vstack(list(cs.values()));idx=objetos_cerca([pp],2.7,pos)
 a=raices[idx].astype(float);a[:,::2]=pos[idx]
 s=silueta(idx,a,3.2);d=distancias(gr,s,1.9);m=bajo(idx,2.4)
 for i,g in enumerate(m):m[i]=sh.transform(g,lambda v:v+pos[idx[i]]-xz[idx[i]])
 v=distancias(gr,m,1.5)
 r=idx[(d<1.22)|(v<.4)]
 print('solapes',len(r),r[:6],flush=True);return r
def corregir():
 lista=traslados()
 a=mirar(lista);prev={v['ix']for v in lista}
 extra={}
 for j in a:
  if j not in prev:
   lista.append(dict(ix=j,id=ob['ids'][sel[j]],pos=xz[j],anterior=puntos(sel[[j]])[0],tipo=tipos[j],causas=['acceso_ferroviario'],cambio=False,r=cat[str(mi[j])]['radio']))
  extra[str(j)]=dict(ix=int(j),casos=['acceso_ferroviario'],pendiente=True)
 save(D/'lateral.json',lista);save(D/'mover_lateral.json',extra)
 resolver('lateral','mover_lateral','arbolado_final',nuevas())
 f=read(D/'arbolado_final.json');p=mirar(f);assert not len(p)
 recolocar(terreno_final(),f)
if __name__=='__main__':corregir()
