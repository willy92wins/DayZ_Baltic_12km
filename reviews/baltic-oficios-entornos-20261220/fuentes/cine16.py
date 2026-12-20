from trazas16 import *
@lru_cache(None)
def cine():
 l=lugar(6);uid,=l.ids
 o=l.area[l.area['ids']==uid][0];n=N[o['model']];s=forma(n)
 x,z,g=-3.85,.46,13.
 p=l.w([x,z]);h=float(piso(l,[x,z]))+l.xyz[1]
 a=l.d['rumbo']-g
 pos=np.r_[p[0],h,p[1]]
 ma=s.matrix(pos,mat(a));v=s.mundo(ma)
 huella=sh.convex_hull(sh.multipoints(l.l(v[:,::2])))
 apoyo=v[s.v['V'][:,1]<=s.v['V'][:,1].min()+.00015]
 d=apoyo[:,1]-l.xyz[1]-piso(l,l.l(apoyo[:,::2]))
 assert d.max()<-.049 and d.min()>-.191 and len(apoyo)>=16
 zonas=l.fijas[19402539]
 pisadas=sh.multipoints(l.l(apoyo[:,::2]))
 assert zonas[3].covers(pisadas)
 distancias={}
 for row in l.area:
  k=int(row['ids'])
  if k not in l.fijas or k==uid:continue
  t=local(l,row,'V');t=t[(t[:,:,1].max(1)>.179)&(t[:,:,1].min(1)<2.78)]
  if not len(t):continue
  t=t[np.linalg.norm(t[:,:,[0,2]]-[x,z],axis=2).min(1)<8]
  if not len(t):continue
  distancias[k]=float(sh.distance(sh.convex_hull(sh.multipoints(t[:,:,[0,2]])),huella).min())
 assert min(distancias.values())>1.,distancias
 pasos=[float(huella.distance(p))for k,p in l.red.items()if k.startswith('acceso')]
 assert min(pasos)>1.05
 red={k:float(p.distance(huella))for k,p in l.red.items()if not k.startswith('acceso')}
 margen=float(huella.distance(libre(6)))
 assert margen>.18,margen
 doc=dict(id=uid,origen=pos,rumbo=a,modelo=n,soportes=len(apoyo),apoyo_mm=np.array([d.min(),d.max()])*1000,pasos=pasos,separacion=[min(distancias.values()),margen],red=red)
 cambio=dict(id=uid,path=n,prevpath=n,antes=o['matrix'],matrix=ma,uso='oficio',ref='Oficio.06',sha=s.sha)
 return doc,cambio,huella,distancias
if __name__=='__main__':
 d,t,pol,dist=cine();print(d,t,dist)
 save(E/'cine.json',dict(estado='Mismo panel y mismo identificador. Los dos postes pisan la plaza.',medidas=d,cambio=t,distancias=dist))
