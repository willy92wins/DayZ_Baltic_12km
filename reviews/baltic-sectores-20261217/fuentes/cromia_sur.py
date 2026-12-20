from flexion import *
def centro(o):return np.round((o.raw.min(0)+o.raw.max(0))/2.)
def tinte(o):
 if getattr(o,'nombre',None)=='pliussa_alto' or o.k=='Pliussa':return 'pliussa_alto'
 return 'surpaso'+o.k[1:3]
def peso_cauce(o,root,t,v,r):
 mat=world+'/streams/data/'+tinte(o)+'.rvmat'
 mask=world+'/streams/data/'+tinte(o)+'_mask.paa'
 lamina=np.vstack([o.ts['vista'][~np.isin(o.ix['vista'],o.ids)],v])
 cx,cz=centro(o)
 banco=True
 # Mezcla de arena y grava húmeda con la cubierta real del suelo vecino en el contorno. Imagen propia, ninguna tesela del atlas previo cambia.
 W0=512;w=96.;st=w/W0
 x=cx+(np.arange(W0)+.5-W0/2)*st;z=cz-(np.arange(W0)+.5-W0/2)*st
 xx,zz=np.meshgrid(x,z);q=np.c_[xx.ravel(),zz.ravel()]
 def medir(p):return np.hstack([p.top(z)for z in np.array_split(q,6)]).reshape(xx.shape)
 bed=medir(Plano(r));wat=medir(Plano(lamina))
 water=np.maximum(wat,.76);ground=suelo(q,t).reshape(xx.shape)
 ht=np.maximum(bed,ground);expuesto=bed>ground-.01;mojado=ht<water
 dist=(ndi.distance_transform_edt(~mojado)-ndi.distance_transform_edt(mojado))*st
 lim=(ndi.distance_transform_edt(expuesto)-ndi.distance_transform_edt(~expuesto))*st
 # Cargar los píxeles pertinentes de la cobertura final de la zona.
 cells=np.zeros((W0,W0,3),'f')
 a=np.memmap(D/'piel7/m0.dxt','B','r',shape=(3072,3072,16))
 for j in np.unique((12288-zz).astype(int)//384):
  for i in np.unique(xx.astype(int)//384):
   roi=(((12288-zz)//384)==j)&((xx//384)==i)
   b=np.array(dds(a[96*j:96*(j+1),96*i:96*(i+1)].tobytes(),384,384,0xff05))
   cells[roi]=b[np.floor(12288-zz[roi]).astype(int)%384,np.floor(xx[roi]).astype(int)%384,:3]/255.
 bosque=ndi.gaussian_filter(cells[:,:,0],2.65)
 herb=ndi.gaussian_filter(cells[:,:,1:].sum(2),2.65)
 m=.45*np.sin(1.45*xx+.52*zz)+.33*np.cos(1.81*zz-.49*xx)+.22*np.sin(3.21*xx+2.7*zz)
 b=.46*np.cos(.91*xx-1.6*zz)+.29*np.cos(2.61*xx+1.31*zz)+.25*np.sin(5.42*xx-4.52*zz)
 y=.48*np.cos(.46*xx-.19*zz)+.32*np.sin(.31*zz+.75*xx)+.2*np.sin(1.4*xx+1.55*zz)
 borde=np.maximum(1.-mix(lim,.04,1.12+.24*b),1.-mix(bed-ground,.012,.2))
 seco=mix(dist+.14*m,.015,1.41);alto=mix(dist+.22*m-.27*y,.06,2.35)
 punta=mix(dist,-.24,.49)*borde
 arbol=seco*(.17+.77*alto)*(.16+.48*bosque+.072*y+.082*m)
 hoja=seco*(.19+.81*alto)*(.08+.45*herb-.055*b-.04*m)
 arbol=arbol*(1.-punta)+punta*(.9*bosque+.026)
 hoja=hoja*(1.-punta)+punta*(.86*herb+.024)
 piedra=(.73+.081*b+.06*y)*(1.-mix(dist-.25*m-.17*y,-.28,1.15))+.11*(1.-alto)
 piedra=(1.-punta)*piedra+punta*.63*(1.-np.minimum(1.,bosque+herb))
 if banco:
  # En la franja junto al agua domina la arena lavada con lentes discontinuas de grava húmeda.
  mancha=np.clip(.55+.55*y+.52*m+.31*b,0.,1.)
  linde=1.-mix(dist-.13*m-.19*y,-.07,1.66)
  piedra=(.47+.31*mancha-.069*b)*(linde*.93+.077) * (1.-.55*punta)+.38*punta*(1-np.minimum(1.,bosque+herb))
  seco=mix(dist-.21*b+.11*m,.22,1.62)
  arbol=arbol*(.23+.6*seco)+.054*mancha*seco
  hoja=hoja*(.64+.24*seco)+.092*(1.-mancha)*seco
 rgb=ndi.gaussian_filter(np.maximum(0.,np.stack([piedra,arbol,hoja],-1)),(.84,.84,0.))
 rgb/=np.maximum(1.,rgb.sum(-1,keepdims=True));im=np.uint8(np.rint(rgb*255.))
 bf=io.BytesIO();Image.fromarray(im).save(bf,format='PNG');png=put(root/'pesos'/Path(mask).with_suffix('.png').name,bf.getvalue())
 f=root/'project'/mask;f.parent.mkdir(exist_ok=True,parents=True)
 exe=ff.cc.BINARIZE.parents[1]/'ImageToPAA/ImageToPAA.exe'
 assert sha(exe)=='0b786037fc708931bcc85088ba69648bcf57463bcf3b1d3a21a35f29b9c2344a'
 if not f.exists():
  cp=sp.run([str(exe),str(png),str(f)],capture_output=True,timeout=60,creationflags=sp.CREATE_NO_WINDOW,cwd=root)
  assert cp.returncode==0 and f.is_file()and f.stat().st_size>0
 dec=principal(f.read_bytes())[:,:,:3]
 diff=abs(dec.astype(float)-im)/255.;assert dec.shape==im.shape and diff.mean()<.025 and np.percentile(diff,99)<.135
 data=recurso(world+'/streams/data/riberas51_arena.rvmat');ref=data.decode('ascii')
 assert ref.count('riberas51_mask')==1
 tx=ref.replace('riberas51_mask',tinte(o)+'_mask')
 deps=re.findall(r'texture="(dz\\[^"]+)"',tx)
 assert len(deps)==8 and mask.replace('/','\\')in tx
 pm=put(root/'project'/mat,tx.encode('ascii'))
 nota=dict(origen=code(data),archivos={mat:sha(pm),mask:sha(f)},png=sha(png),herramienta=sha(exe),tamano=W0,campo_m=w,recursos={s:sha(ff.P/s)for s in deps},error_medio=float(diff.mean()),p99=float(np.percentile(diff,99)))
 nota.update(origen_mundo=centro(o))
 save(root/(o.k+'-mezcla.json'),nota);return nota

def mezclar(root):
 notas={}
 for k in (s13,s14):
  o,t,v,a,r=serie_paso(k,False)
  notas[k]=peso_cauce(o,root,t,v,r)
  print(k,notas[k]['error_medio'],notas[k]['p99'],flush=True)
 save(root/'texturas.json',dict(archivos={n:pin for p in notas.values()for n,pin in p['archivos'].items()},mascaras=notas))
if __name__=='__main__':mezclar(D/sys.argv[1])
