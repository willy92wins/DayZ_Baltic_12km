from abrigar import *
def material_nuevo(data,k):
 s=data.decode('ascii')
 # Usar el árido claro con su relieve coincidente y conservar la misma escala métrica en todo el cauce.
 def una(o,n):
  nonlocal s
  assert s.count(o)==1,(k,o,s.count(o))
  s=s.replace(o,n)
 amb,dif={
 'S13d':('1.01,1.074,0.979','1.042,1.115,1.008'),
 'S14b':('1.031,1.114,1.024','1.07,1.155,1.075'),
 'Saba':('1.034,1.109,1.005','1.038,1.116,1.019')
 }[k]
 for nombre,v in [('ambient',amb),('diffuse',dif)]:una(nombre+'[]={0.936,1.005,0.888,1}',nombre+'[]={'+v+',1}')
 una(r'dz\water\streambed\data\cp_stream_gravel_co.paa',r'dz\rocks\data\maintextures\terrain\cp_gravel_co.paa')
 t1=r'dz\rocks\data\maintextures\terrain\cp_gravel_nohq.paa'
 t2='#(argb,8,8,3)color(0.5,0.5,1,1,NOHQ)'
 una(t2,'_normal1_');una(t1,t2);una('_normal1_',t1)
 deps=re.findall(r'texture="(dz\\[^"]+)"',s)
 assert len(deps)==8 and all((ff.P/p).is_file()for p in deps)
 assert [w for w in re.findall(r'uvSource="([^"]+)"',s)]==['tex']*4+['tex1','tex','tex','tex1']
 return s.encode('ascii'),{a:sha(ff.P/a)for a in deps}
def nuevo_manto(p,z,t,v,r,k):
 n=512;w=64. if k=='Saba'else 96.
 x0,z0=(4803.,5379.) if k=='Saba' else centro(Curso(k))
 x=x0+(np.arange(n)+.5-.5*n)*(w/n);y=z0-(np.arange(n)+.5-.5*n)*(w/n)
 xx,zz=np.meshgrid(x,y);q=np.c_[xx.ravel(),zz.ravel()]
 def medir(tris):
  pl=Plano(tris)
  return np.hstack([pl.top(b)for b in np.array_split(q,6)]).reshape(xx.shape)
 g=suelo(q,t).reshape(xx.shape);rio=medir(v);gr=medir(r)
 alto=np.maximum(g,gr);cota=np.maximum(.776,rio)
 tie=gr-g;seco=alto>=cota
 dt=(ndi.distance_transform_edt(seco)-ndi.distance_transform_edt(~seco))*(w/n)
 # Arenas lavadas que se abren en manchas también sobre la franja seca. La transición se mide a la corriente real.
 nv=alto-cota
 rng=np.random.default_rng({'S13d':64135,'S14b':13955,'Saba':318556}[k])
 def azar(d):
  a=ndi.gaussian_filter(rng.normal(size=dt.shape),sigma=d*n/w);return a/a.std()
 a=azar(1.63);b=azar(.67);c=azar(.32);d=azar(.16)
 lentes=.38*a+.36*b+.17*c+.09*d
 seco0=mix(dt+.16*lentes,-.24,.58)
 cerca=mix(np.minimum(.98,dt)*.56+np.minimum(nv,.60)*1.95+.19*lentes,-.08,.61)
 hojas=p[:,:,2].astype(float)/255.
 arbol=p[:,:,1].astype(float)/255.
 # La mezcla periférica no debe formar una cinta de color uniforme en la ribera.
 fuera=1.-mix(tie,.018,.245)
 encontro=(1.-mix(dt+.295*lentes,.03,1.02))*(1.-fuera*.64*seco0)
 inter=mix(.4*a-.28*b+.32*c+.16*d,-.36,.63)
 guijarros=.056+.15*inter+(.667+.087*inter)*encontro+np.maximum(0.,-.13*lentes)
 hoja=hojas*(.45+.32*inter)+seco0*mix(b+.45*a+.28*d,.42,1.98)*.153
 raiz=arbol*(.32+.19*inter)+seco0*mix(c-.65*a+.34*d,.81,2.52)*.147
 if k=='Saba':
  # La arena de la salida es más fría, como el suelo que rodea la cala. Evitar aclarar de golpe el límite de pleamar.
  guijarros=.15+.20*inter+.486*encontro+.075*np.maximum(-1.,np.minimum(c,1.))
  hoja+=.03*seco0
 rgb=np.stack([guijarros,raiz,hoja],-1)
 # Mantener exactamente la mezcla profunda, ajustar orilla, exposición y talud sin alterar sus triángulos.
 f=mix(dt,-.92,-.22)*mix(gr-g,-.24,-.042)
 rgb=f[:,:,None]*rgb+(1.-f[:,:,None])*z[:,:,:3].astype(float)/255.
 rgb=ndi.gaussian_filter(np.maximum(0.,rgb),(.68,.68,0.))
 rgb/=np.maximum(1.,rgb.sum(-1,keepdims=True))
 im=np.rint(rgb*255.).clip(0,255).astype('B')
 mask=(tie>=0.)&(dt>=0.)&(dt<4)
 def stats(x):return np.round(np.mean(x[mask],0),4)
 return im,dict(superficie_m2=mask.sum()*(w/n)**2,antes=stats(p),despues=stats(im))
def empaquetar_mask(root,k,t,v,r,detalle=None,matiz=None):
 base=D/('saba6'if k=='Saba'else 'cauces3')
 titulo='sababrava'if k=='Saba'else 'surpaso'+k[1:3]
 origen=world+'/streams/data/'+titulo
 indices=read(base/'texturas.json')['archivos']
 imname=origen+'_mask.paa';mt=origen+'.rvmat'
 px=base/'project'/imname;mv=base/'project'/mt
 assert sha(px)==indices[imname] and sha(mv)==indices[mt]
 rgb=principal(px.read_bytes())
 mm,stat=nuevo_manto(rgb,rgb,t,v,r,k)
 if detalle is not None:mm,stat=detalle(mm,stat,t,v,r,k)
 png=io.BytesIO();Image.fromarray(mm).save(png,format='PNG');nombre=put(root/'pesos'/(titulo+'_mask.png'),png.getvalue())
 destino=root/'project'/imname;destino.parent.mkdir(parents=True,exist_ok=True)
 exe=ff.cc.BINARIZE.parents[1]/'ImageToPAA/ImageToPAA.exe'
 assert sha(exe)=='0b786037fc708931bcc85088ba69648bcf57463bcf3b1d3a21a35f29b9c2344a'
 if not destino.exists():
  cp=sp.run([str(exe),str(nombre),str(destino)],capture_output=True,timeout=60,creationflags=sp.CREATE_NO_WINDOW,cwd=root)
  assert cp.returncode==0 and destino.is_file()and destino.stat().st_size>0
 dec=principal(destino.read_bytes());dif=abs(dec.astype(float)-mm)/255.
 assert dec.shape==mm.shape and dif.mean()<.025 and np.percentile(dif,99)<.135
 mat,dep=material_nuevo(mv.read_bytes(),k)
 if matiz is not None:mat=matiz(mat,k)
 assert imname.replace('/','\\').encode()in mat
 fn=put(root/'project'/mt,mat)
 data=dict(archivos={mt:sha(fn),imname:sha(destino)},anteriores={i:indices[i] for i in [mt,imname]},color=stat,error=dif.mean(),p99=np.percentile(dif,99),recursos=dep,fuente=sha(nombre),conversor=sha(exe))
 print(k,stat,np.round([data['error'],data['p99']],4),flush=True)
 return data
def sur(tag):
 root=D/tag;lista={}
 t=np.load(D/'cauces3/altura_prueba.npy')
 for k in [s13,s14]:
  with np.load(D/'cauces3'/(k+'-lectura.npz'))as b:
   lista[k]=empaquetar_mask(root,k,t,b['vista'],b['gravaV'])
 save(root/'obra.json',dict(archivos={a:g for f in lista.values() for a,g in f['archivos'].items()},mascaras=lista))
if __name__=='__main__':sur(sys.argv[1])
