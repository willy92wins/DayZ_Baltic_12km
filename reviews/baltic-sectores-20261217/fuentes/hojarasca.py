from limos import *
from revestir_arroyos import preparar_terminacion,identidad
def matiz_seco(root,k):
 # P:/dz/water/streambed/data/streambed_leaf_long_snake.rvmat:53-55,119-120,142-145.
 # TexGen4 utiliza el segundo juego de UV, común a los trozos de cada arroyo.
 base=D/'cauces6'
 origen=read(base/'texturas.json')['mascaras'][k]
 ruta=world+'/streams/data/'+tinte(Curso(k))
 mm=ruta+'_mask.paa';mt=ruta+'.rvmat';mc=ruta+'_mc.paa'
 for f in (mm,mt):assert sha(base/'project'/f)==origen['archivos'][f]
 art=put(root/'project'/mm,(base/'project'/mm).read_bytes())
 p=principal(art.read_bytes())[:,:,:3].astype(float)/255.
 marc=Path(mm).with_suffix('.png').name
 put(root/'pesos'/marc,(base/'pesos'/marc).read_bytes())
 n=len(p);assert n==512
 cx,cz=centro(Curso(k));w=96.
 xx,zz=np.meshgrid(cx+(np.arange(n)+.5-.5*n)*(w/n),cz-(np.arange(n)+.5-.5*n)*(w/n))
 q=np.c_[xx.ravel(),zz.ravel()]
 def medir(tris):
  pl=Plano(tris)
  return np.hstack([pl.top(b)for b in np.array_split(q,6)]).reshape(xx.shape)
 t=np.load(base/'altura_prueba.npy');g=suelo(q,t).reshape(xx.shape)
 pt=np.load(base/(k+'-lectura.npz'))
 r=medir(pt['gravaV']);v=medir(pt['vista'])
 borde=ndi.distance_transform_edt(r>=g)*w/n
 dh=r-g
 seco=ndi.distance_transform_edt(np.maximum(g,r)>=v)*w/n
 arena,hojas,prado=p.transpose(2,0,1)
 aliso=ndi.gaussian_filter(hojas,1.35)
 rng=np.random.default_rng(221633 if k==s13 else 613530)
 def campo(l):
  a=ndi.gaussian_filter(rng.normal(size=p.shape[:2]),l*n/w)
  return a/a.std()
 a=campo(1.16);b=campo(.49);c=campo(.20);d=campo(.072)
 grano=.41*a+.29*b+.18*c+.12*d
 exterior=np.maximum(1.-mix(borde+.22*grano,.24,1.94),1.-mix(dh,.036,.34))
 activo=mix(dh,-.22,-.064)*mix(seco,.39,.99)
 if k==s13:
  zona=(1.-mix(np.hypot((xx-3760.4)/6.,(zz-2240.)/5.),.75,1.61))
  # La hojarasca del margen que recibe sol quedaba casi un 40 % más clara que el pinar.
  densidad=mix(aliso+.079*grano,.11,.73)
  alpha=(.15+.411*zona)*densidad*(.75+.25*exterior)+.099*zona*exterior*(1.-densidad)
  color=[21.,19.,15.]
  tono=np.ones_like(a)[:,:,None]*color
 else:
  # Cantos fríos de tamaño desigual. La cara húmeda y el agua quedan sin velo.
  claro=1.-mix(np.hypot((xx-5906.94)/3.7,(zz-1487.)/3.15),.53,1.41)
  oscuro=1.-mix(np.hypot((xx-5906.61)/2.59,(zz-1492.35)/2.77),.44,1.27)
  opuesta=1.-mix(np.hypot((xx-5913.33)/2.47,(zz-1492.)/5.5),.55,1.46)
  zonas=np.maximum.reduce([claro,oscuro,opuesta])
  alpha=(.39*claro+.393*oscuro+.352*opuesta+.056)*(exterior*.72+.28)*mix(seco,.55,1.52)
  tono=np.ones_like(a)[:,:,None]*[77.,70.,58.]
  tono+=claro[:,:,None]*[13.,17.,23.]+opuesta[:,:,None]*[8.,13.,17.]
  tono=oscuro[:,:,None]*[24.,22.,19.]+(1.-oscuro[:,:,None])*tono
 f=ndi.gaussian_filter(np.clip(alpha*(1.+.158*grano+.09*d)*activo,0.,.628),.64)
 f[seco<.3]=0.
 rgb=tono*(1.+.093*grano+.056*d)[:,:,None]
 im=np.uint8(np.rint(np.dstack((rgb,f*255.))).clip(0,255))
 buff=io.BytesIO();Image.fromarray(im).save(buff,format='PNG');nom=put(root/'pesos'/Path(mc).with_suffix('.png').name,buff.getvalue())
 exe=ff.cc.BINARIZE.parents[1]/'ImageToPAA/ImageToPAA.exe'
 assert sha(exe)=='0b786037fc708931bcc85088ba69648bcf57463bcf3b1d3a21a35f29b9c2344a'
 destino=root/'project'/mc
 if not destino.exists():
  cp=sp.run([str(exe),str(nom),str(destino)],capture_output=True,timeout=60,creationflags=sp.CREATE_NO_WINDOW,cwd=root)
  assert cp.returncode==0 and destino.is_file()and destino.stat().st_size>0
 dec=pixeles(destino.read_bytes());alpha=dec[:,:,3]
 err=abs(im[:,:,3].astype(float)-alpha);assert dec.shape==im.shape and err.mean()<1.1 and max(alpha.ravel())>74
 assert alpha[seco==0.].max()<7
 original=(base/'project'/mt).read_bytes()
 old=rb'dz\water\streambed\data\streambed_empty_mc.paa'
 assert original.count(old)==1 and b'texGen="4"'in original.split(b'class Stage9')[1].split(b'class Stage10')[0]
 mat=original.replace(old,mc.replace('/','\\').encode('ascii'))
 text=put(root/'project'/mt,mat)
 salida=dict(origen,archivos={mt:sha(text),mm:sha(art),mc:sha(destino)},tinte=dict(fuente=sha(nom),archivo=sha(destino),alfa_max=alpha.max(),efecto_m2=np.sum(alpha*(r>=g))/255.*(w/n)**2,derrama_en_agua=int(alpha[seco==0.].max()),error_medio=err.mean()))
 salida['recursos'].pop(old.decode('ascii'))
 print(k,salida['tinte'],flush=True)
 return salida
def ejecutar(banco,tag):
 root=D/banco
 mascaras={k:matiz_seco(root,k)for k in (s13,s14)}
 save(root/'obra.json',dict(archivos={n:pin for q in mascaras.values()for n,pin in q['archivos'].items()},mascaras=mascaras,tinte=True))
 work=D/tag;base=D/'cauces6'
 preparar_terminacion(tag,banco,base.name)
 if not (work/'obra.json').exists():revision(tag,'cauces5','cauces6/agrupaciones')
 identidad(tag,base.name)
 for n in ('altura_prueba.npy','wrp.json','rebaje.json','dibujo.npz'):
  if not (work/n).exists():os.link(base/n,work/n)
  assert (work/n).samefile(base/n)
 for p in (base/'agrupaciones').glob('*.npz'):put(work/'agrupaciones'/p.name,p.read_bytes())
if __name__=='__main__':ejecutar(*sys.argv[1:])
