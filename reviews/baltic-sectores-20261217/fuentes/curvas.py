from definitivo import *
from reenvio import tramo
from reparto_fino import resolver
def enlace(k,via0,desde,signo,long0,p,ratio=.81):
 inicio,dir0=tramo(via0,desde)
 g=equi(p,.5);s=cum(g);idx=np.searchsorted(s,long0);idx=min(idx,len(s)-3)
 final=g[idx];v=unit(g[idx+2]-g[idx-2])
 if k=='N14':inicio=ejes[89][0];dir0=unit(final-inicio)
 if k=='N13':inicio=tramo(89,desde)[0]
 t=arco(inicio,final,dir0*signo if k!='N14'else dir0,v,ratio)
 return equi(np.vstack([t,g[idx+1:]]),.55)
def curva():
 ant=red_final()
 retoques={}
 for k,i,j,f,m,w in [
 ('N01',3,719,1,25,.89),('N02',3,887,-1,42,.92),('N03',25,3478,1,125,.86),
 ('N08',68,129,1,54,1.15),('N09',68,416,-1,25,1.05),('N10',68,1157,1,16,.91),
 ('N11',68,1522,-1,10,.88),('N12',84,332,1,27,.89),('N13',89,457,1,41,1.13),
 ('N14',89,0,1,103,.82),('N15',89,255,-1,42,.97)]:
  q=enlace(k,i,j,f,m,ant[k],w)
  retoques[k]=q
 t=terreno_final()
 for k,r in retoques.items():
  g=equi(r,.5);s=cum(g);z=suelo(g,t)
  v=unit(np.diff(g,axis=0));angulo=np.rad2deg(np.arccos(np.clip(np.sum(v[9:]*v[:-9],1),-1,1)))
  print(k,round(s[-1]),round(via().query(g)[0].min(),1),round(np.max(abs(np.diff(z)/np.diff(s))),2),round(angulo.max()),np.min(agua[celda(*g.T)]).round(1))
 inundado=revision_actual(retoques);assert not inundado,inundado
 tr=read(D/'ramales.json')['retirar']
 tr.update({'3':[(719,887)],'25':[(3290,3360),(3478,3878)],'68':[(129,416),(1157,1522)],'84':[(332,484)],'89':[(0,255),(457,489)]})
 save(D/'curvas_v2.json',dict(rutas=retoques,retirar=tr))
def caminos():
 a=read(D/'curvas_v2.json')['rutas']
 return {**red_final(),**{k:np.asarray(p)for k,p in a.items()}}
def comprobar(lista,cs):
 pos=xz.astype(float);r=np.array([v['ix']for v in lista]);pos[r]=np.array([v['pos']for v in lista])
 gr=grupo_lineas(cs.values());pp=np.vstack([equi(p,1.5)for p in cs.values()]);idx=objetos_cerca(np.array_split(pp,4),2.7,pos)
 a=raices[idx].astype(float);a[:,::2]=pos[idx]
 s=silueta(idx,a,3.2);d=distancias(gr,s,1.9);m=bajo(idx,2.4)
 for i,g in enumerate(m):m[i]=sh.transform(g,lambda v:v+pos[idx[i]]-xz[idx[i]])
 v=distancias(gr,m,1.5)
 r=idx[(d<1.19)|(v<.35)]
 print('solapes',len(r),r[:6],flush=True);return r
def plantar():
 lista=read(D/'arbolado_final.json');cs=caminos();z={k:p for k,p in cs.items()if k in read(D/'curvas_v2.json')['rutas']}
 a=comprobar(lista,z);prev={v['ix']for v in lista}
 extra={}
 for j in a:
  if j not in prev:
   lista.append(dict(ix=j,id=ob['ids'][sel[j]],pos=xz[j],anterior=puntos(sel[[j]])[0],tipo=tipos[j],causas=['curva'],cambio=False,r=cat[str(mi[j])]['radio']))
  extra[str(j)]=dict(ix=int(j),casos=['curva'],pendiente=True)
 save(D/'curva_inicial.json',lista);save(D/'mover_curva.json',extra)
 resolver('curva_inicial','mover_curva','curva_final',cs)
 f=read(D/'curva_final.json');p=comprobar(f,z);assert not len(p)
 recolocar(terreno_final(),f)
if __name__=='__main__':curva()if len(sys.argv)==1 else plantar()
