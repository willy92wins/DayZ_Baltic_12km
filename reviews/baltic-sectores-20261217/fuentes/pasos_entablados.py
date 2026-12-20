from reenvio import *
def local(e,c,d):
 c,d=np.broadcast_arrays(np.asarray(c),np.asarray(d))
 q=orientar(e['linea'],e['k'],c,d)
 z=np.full(c.shape,.232)
 for l in e['lados']:
  side=l['lado'];top=np.interp(c,[-e['ancho'],e['ancho']],l['canto'])
  v=np.clip((d*side-1.42)/(l['largo']-1.42),0.,1.)
  z+=(top-.232)*v
 return q+z[...,None]*ff.UP
def paso(e,m,origin,t):
 hi,med,lo,g,mem,walk=m.lods
 a=e['ancho'];l,r=e['lados'];assert l['ok']and r['ok']
 ini=-l['largo'];fin=r['largo'];N=0
 def loc(c,d,dy=0):return local(e,c,d)+dy*ff.UP-origin
 def rect(b,f,x,y,dy=0.):return np.array([loc(w,u,dy)for u in (x,y)for w in (b,f)])
 D0=[np.linspace(x,y,1+int(np.ceil((y-x)/.88)))for x,y in pairwise([ini,-1.42,0,1.42,fin])]
 dist=np.unique(np.concatenate(D0))
 for w1,w2 in [(-a,0.),(0.,a)]:
  q=np.stack([loc(w1,dist),loc(w2,dist)],1)
  ff.surface(walk,q,rodar,2.,road=True)
  ff.body(g,q-.023*ff.UP,q-.108*ff.UP,True)
 # Cabeza del carril a 24,5 cm sobre el plano de balasto, costados libres para la garganta.
 huecos=[(ini,-1.42),(-1.42,-.811),(-.625,.625),(.811,1.42),(1.42,fin)]
 for x,y in huecos:
  assert y>x
  seg=np.linspace(x,y,1+int(np.ceil((y-x)/.238)))
  for v,w in pairwise(seg):
   p=rect(-a,a,v+(.0018 if v!=ini else 0.),w-(.0018 if w!=fin else 0.))
   bot=p-.104*ff.UP
   u0=.03*(N%4);v0=.791*((.381966*N+.241*e['k'])%1.)
   uv=np.array([[u0,v0],[u0+.86,v0],[u0,v0+.098],[u0+.86,v0+.098]])
   if N%3==2:uv[:,0]=1.-uv[:,0]
   ff.block(hi,np.vstack([p,bot]),ff.BOX,tablones,np.vstack([uv,uv+[.015,.043]]));N+=1
  for v,w in pairwise(np.linspace(x,y,1+int(np.ceil((y-x)/2.3)))):
   ff.prism(med,rect(-a,a,v,w),.105,tablones)
 for v,w in [(ini,-1.42),(-1.42,1.42),(1.42,fin)]:ff.prism(lo,rect(-a,a,v,w),.18,tablones)
 soportes=[]
 for side,x in [(-1.,ini),(1.,fin)]:
  vanos=np.linspace(1.43,abs(x),1+int(np.ceil((abs(x)-1.43)/1.52)))
  for w in (-a+.20,0.,a-.20):
   for j,k in pairwise(vanos):
    p=rect(w-.075,w+.075,side*j,side*k,-.098)
    for lod in (hi,med):ff.prism(lod,p,.132,ff.TIES)
   if abs(w)<.10:continue
   for j in np.linspace(2.98,abs(x)-.54,max(2,int(np.ceil((abs(x)-3.5)/1.48))+1)):
    p=rect(w-.083,w+.083,j*side-.081,j*side+.081,-.218)
    suelo0=suelo((p+origin)[:,::2],t)-origin[1]
    if np.max(p[:,1]-suelo0)<-.048:continue
    bot=p.copy();bot[:,1]=np.minimum(p[:,1]-.11,suelo0-.157)
    for lod in (hi,med):ff.prism(lod,p,.203,ff.TIES,bottom=bot)
    soportes.extend(bot+origin)
 # Mantener un ancho útil a la altura de los raíles, sin vallas u objetos con los que engancharse.
 q=local(e,np.linspace(-a,a,81)[None,:],np.array([ini,fin])[:,None]).reshape(-1,3)
 err=q[:,1]-suelo(q[:,::2],t)
 assert np.min(err)>.009 and np.max(err)<.096,(np.min(err),np.max(err))
 pts=np.asarray(soportes);assert len(pts)>0
 apoyo=suelo(pts[:,::2],t)-pts[:,1]
 assert np.min(apoyo)>.154
 return dict(paso=e['clave'],traza=e,tablas=N,encuentros_m=[min(err),max(err)],apoyos=len(pts)//4,apoyo_min=float(np.min(apoyo)))
def publicar(root):
 t=np.load(C/'hr.npy')
 d=read(D/'ramales.json')['cruces'];obj=read(F/'via01/objetos.json')
 obras={};fuente=F/'via01/project'/world/'rail'
 for k,e in d.items():
  meta,=[a for a in obj if a['line']==e['linea']and a['start']<e['k']<a['end']]
  n=meta['name']+'.p3d';dr=world+'/rail/'+n
  mod=ns.index(dr);idx,=np.flatnonzero(ob['model']==mod);b=recurso(dr)
  org=np.array(meta['origin']);assert np.array_equal(ob['matrix'][idx,9:],org)and int(ob['ids'][idx])==meta['id']
  assert sha(F/'via01/native/output'/n)==code(b)and sha(fuente/n)==meta['sha']
  data=(fuente/n).read_bytes();m=ff.py.P3D(io.BytesIO(data));q=io.BytesIO();m.write(q);assert q.getvalue()==data
  a=paso(e,m,org,t);q=io.BytesIO();m.write(q);path=put(root/'project/rail'/n,q.getvalue())
  obras[n]=dict(**a,origen=meta,anterior=code(b),mlod=sha(path),ruta=dr)
 if not (root/'native.log').exists():compilador(root)
 for n,r in obras.items():
  b=recurso(r['ruta']);q=(root/'native/output'/n).read_bytes()
  x,y=[od.ODOL.from_bytes(raw,strict=True)for raw in (b,q)]
  assert not x.lod_errors and not y.lod_errors
  antes=coords(x);hoy=coords(y)
  assert len(antes)==len(hoy)==6 and np.array_equal(xyz(y.model_info.bounding_center),np.zeros(3))
  falta=[float(np.max(cKDTree(b1).query(a1)[0]))if len(a1)else 0. for a1,b1 in zip(antes,hoy)]
  assert max(falta)<.00025,falta
  for i,l in enumerate(x.lods):
   old=caras_originales(l,antes[i]);new=caras_originales(y.lods[i],hoy[i])
   assert not old-new,(i,len(old-new),next(iter(old-new)))
  l=y.lods[-1];assert abs(l.resolution-3e15)<1e9 and rodar in [s.lower().replace('/','\\')for s in l.textures]
  vertices=hoy[-1]+r['origen']['origin'];tabla=Plano(vertices[caras(l)])
  e=r['traza'];a=e['ancho'];ini=-e['lados'][0]['largo'];fin=e['lados'][1]['largo']
  prueba=local(e,np.linspace(-a+.0004,a-.0004,23)[None,:],np.linspace(ini+.0004,fin-.0004,171)[:,None]).reshape(-1,3)
  close=tabla.top(prueba[:,::2]);error=np.abs(close-prueba[:,1]);diff=close-suelo(prueba[:,::2],t)
  print(r['paso'],n,r['tablas'],np.round(r['encuentros_m'],3),round(min(diff),4),round(max(error),4),flush=True)
  assert max(error)<.012 and min(diff)>-.001
  r.update(actual=code(q),puntos_originales_distancia=falta,caras_anteriores=[len(l.faces)for l in x.lods],caras_actuales=[len(l.faces)for l in y.lods],error_huella_max=error.max(),minimo_suelo=min(diff))
 save(root/'obra.json',dict(compiler=binhash,objetos=obras))
if __name__=='__main__':publicar(D/sys.argv[1])
