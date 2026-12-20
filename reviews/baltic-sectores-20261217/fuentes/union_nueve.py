from curvas import *
def terminar():
 d=read(D/'curvas_v2.json');a=d['rutas']
 c=np.asarray(a['N09'])
 lista=read(D/'curva_final.json')
 u0,v=tramo(68,453);an=np.deg2rad(100.)
 q=equi(arco(u0,c[-1],-v,np.array([np.cos(an),np.sin(an)]),1.01),.45)
 assert np.min(agua[celda(*q.T)])>=12.
 assert not revision_actual({'N09':q})
 d['rutas']['N09']=q;d['retirar']['68'][0][1]=453
 save(D/'curvas_v3.json',d)
 a=comprobar(lista,{'N09':q})
 extra={};prev={v['ix']for v in lista}
 for j in a:
  if j not in prev:
   lista.append(dict(ix=j,id=ob['ids'][sel[j]],pos=xz[j],anterior=puntos(sel[[j]])[0],tipo=tipos[j],causas=['curva'],cambio=False,r=cat[str(mi[j])]['radio']))
  extra[str(j)]=dict(ix=int(j),casos=['curva'],pendiente=True)
 save(D/'nueve_inicial.json',lista);save(D/'mover_nueve.json',extra)
 resolver('nueve_inicial','mover_nueve','nueve_final',trazado())
 f=read(D/'nueve_final.json')
 assert not len(comprobar(f,{'N09':q}))
 recolocar(terreno_final(),f)
def trazado():
 return {**red_final(),**{k:np.asarray(p)for k,p in read(D/'curvas_v3.json')['rutas'].items()}}
if __name__=='__main__':terminar()
