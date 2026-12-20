from tejido import *
from emplazar import *
def atlas_terreno(piel,letra):
 f=contener(D/piel)
 v=decode(f['s',2],0xff01)[:,:,:3];m=decode(f['m',2],0xff05)[:,:,:3]
 def zoom(a):
  return np.asarray(Image.fromarray(a.astype('f')).resize((3072,3072),Image.Resampling.BILINEAR))
 origen=D/letra
 if (origen/'altura_prueba.npy').exists():terreno=np.load(origen/'altura_prueba.npy')
 elif (origen/'ribera.json').is_file():terreno=np.load(D/read(origen/'ribera.json')['carpeta']/'terreno.npy')
 elif (origen/'alturas.npy').exists():terreno=np.load(origen/'alturas.npy')
 else:terreno=terreno_final()
 if (origen/'wrp.json').is_file():assert code(terreno.tobytes())==read(origen/'wrp.json')['alturas']
 py,px=np.gradient(ndi.gaussian_filter(terreno,.93))
 sombra=zoom(np.clip(np.exp(np.clip(.29*py-.42*px,-1.,1.)),.70,1.35))
 def especies(k,s):
  layer=campo[k].copy()
  with np.load(origen/'vegetacion.npz'if (origen/'vegetacion.npz').is_file()else C/'vegetacion.npz')as u:
   hit=u['traslado']&(tipos[u['planta']]==k)
   idx=u['planta'][hit];p=xz[idx];q=p+u['nuevo'][hit,::2].astype(float)-u['antes'][hit,::2].astype(float)
  np.add.at(layer,celda(*p.T),-1);np.add.at(layer,celda(*q.T),1)
  assert layer.min()>=0 and int(layer.sum())==int((tipos==k).sum())
  return zoom(ndi.gaussian_filter(layer,s))
 con=especies('conifera',1.38);fr=especies('frondosa',1.11)
 ar=con+fr;ar=np.clip(.96*ar,0,.92)
 # Láminas y mar con la cota del mundo. El trazado de los arroyos se sobredimensiona sólo para lectura cartográfica.
 nivel=np.load(C/'litoral.npz')['y']
 seco=zoom(terreno-nivel)
 agua0=seco<0.
 rios=vigente()['real'].reshape(3072,2,3072,2).any((1,3))
 if (origen/'ribera.json').is_file():
  with np.load(D/read(origen/'ribera.json')['carpeta']/'arena.npz')as u:
   x,z=u['p'].T;rios[3071-(z//4).astype(int),(x//4).astype(int)]=True
 if (origen/'acabado.json').is_file()and (cauces:=read(origen/'acabado.json').get('cauces')):
  with np.load(D/cauces/'dibujo.npz')as f:
   for k in f.files:
    i,j,b=f[k].T;rios[i,j]=b.astype(bool)
 if (origen/'acabado.json').is_file()and (extremo:=read(origen/'acabado.json').get('pliussa')):
  with np.load(D/extremo/'dibujo.npz')as f:
   i,j,b=f['Pliussa'].T;rios[i,j]=b.astype(bool)
 hum0=zoom(hum)
 aproximado=ndi.distance_transform_edt(agua0).astype('f')*4.
 g=np.zeros_like(v)
 for i in range(0,len(v),96):
  s=np.s_[i:i+96]
  hh=np.array(v[s],dtype='f')
  peso=np.float32(m[s])/255.
  tapiz=np.clip(hh*1.35+[82,83,60],0,245)
  tapiz=.59*tapiz+.41*([192,162,119]+peso@np.float32([[-89,-58,-49],[-26,10,-16],[-68,-28,-29]]))
  natural=fr[s]/(.03+con[s]+fr[s])
  bosque=hh*.54+[13,60,44]+natural[...,None]*np.array([55,24,-6])
  pr=ar[s][...,None]
  color=(tapiz*(1-pr)+bosque*pr)*sombra[s][...,None]
  cui=hum0[s][...,None]*.44
  color=(1-cui)*color+cui*[74,122,107]
  foreshore=np.exp(-np.maximum(seco[s],0)*3)*.51
  color=color+(foreshore[...,None])*([213,188,141]-color)
  mar=np.minimum(aproximado[s]/135.,1.)
  mar=.31*mar+.69*np.clip(.07-seco[s]*.34,0.,1.)
  noise=1.5*np.sin(aproximado[s]*.074)*np.exp(-aproximado[s]*.006)
  agua_col=np.array([94.,161.,161.])+mar[...,None]*np.array([-65.,-75.,-56.])+noise[...,None]
  agua_col[rios[s]&~agua0[s]]=[86.,151.,164.]
  color=np.where((agua0[s]|rios[s])[...,None],agua_col,color)
  g[s]=np.uint8(np.clip(np.rint(color),0,255))
 img=Image.fromarray(g)
 img.save(D/letra/'carta.webp',quality=84,method=4)
 img.resize((998,998),Image.Resampling.LANCZOS).save(D/letra/'carta.jpg',quality=91)
 print('base 4 m',img.size,(D/letra/'carta.webp').stat().st_size,flush=True)
def simplificada(p,tol=1.0):
 p=np.asarray(p);assert len(p)>1
 return np.round(np.array(sh.simplify(sh.LineString(p),tol,preserve_topology=False).coords),1).tolist()
def lineas(letra):
 cortes=read(D/'curvas_v3.json')['retirar']
 pistas=[]
 for i,p in ejes.items():
  g=equi(p,.8);s=cum(g);ok=np.ones(len(g),bool)
  for a,b in cortes.get(str(i),[]):ok&=(s<a)|(s>b)
  cambios=np.diff(np.r_[False,ok,False].astype(int))
  for a,b in zip(np.flatnonzero(cambios==1),np.flatnonzero(cambios==-1)):
   if b-a>2:pistas.append(simplificada(g[a:b],.98))
 via=tramovia()
 nuevas=list(caminos().items())
 z={'tren':[simplificada(v,.85)for v in atlas['tracks']],
 'caminos':[simplificada(v,.49)for k,v in nuevas],
 'ids':[k for k,v in nuevas],'pistas':pistas,
 'principales':[simplificada(s['p'])for s in viario if s['cat']==0],
 'carreteras':[simplificada(s['p'])for s in viario if s['cat']!=0]+[simplificada(p,.55)for p in via[len(viario):]if len(p)>1],
 'estaciones':[dict(nombre=s['name'],p=s['pos'],linea=s['line'])for s in stops]}
 save(D/letra/'lineas.json',z)
 print('tramos',[(k,len(v))for k,v in z.items()],flush=True)
if __name__=='__main__':lineas(sys.argv[1]);atlas_terreno(sys.argv[2],sys.argv[1])
