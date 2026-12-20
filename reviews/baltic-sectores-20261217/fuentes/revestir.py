from tejido import *
def parche(i,j,l,a,origen):
 step=1<<l;vi=128//step;orx=(i*384-64)//(4*step);ory=(j*384-64)//(4*step)
 y0=max(0,ory);x0=max(0,orx);y1=min(len(a),ory+vi);x1=min(len(a),orx+vi)
 v=np.frombuffer(origen,'B').reshape(vi,vi,-1).copy()
 v[y0-ory:y1-ory,x0-orx:x1-orx]=a[y0:y1,x0:x1,:]
 return v.tobytes()
def revestir(root):
 area=read(root/'areas.json')
 for p in root.glob('*.dxt'):assert area['sha'][p.name]==sha(p)
 conjunto=contener(root)
 with zipfile.ZipFile(root/'piel.zip','x',compression=zipfile.ZIP_STORED)as dst:
  tabla_piel={}
  for k in 'ms':
   for j in range(32):
    for i in range(32):
     n=capa(i,j,k);src=recurso(n);tipo,ofs,hdr,old=extraer(src)
     data={l:parche(i,j,l,conjunto[k,l],old[l][3])for l in levels}
     if any(old[l][3]!=t for l,t in data.items()):
      rgba=np.array(dds(data[0],512,512,tipo))
      result=ensamblar(src,data,rgba)
      assert len(src)<575000 and len(result)<580000
      tabla_piel[n]=dict(base=code(src),resultado=code(result),previo=len(src),bytes=len(result))
      item=zipfile.ZipInfo(n,(2026,12,17,0,0,0));dst.writestr(item,result)
    if j%8==7:print('aplicado',k,j+1,len(tabla_piel),flush=True)
 save(root/'piezas.json',tabla_piel)
 print('capas',sum(x['previo']for x in tabla_piel.values()),sum(x['bytes']for x in tabla_piel.values()),flush=True)
def comparar(root):
 # Reabrir las copias finales y cotejar cada bloque común en los dos ejes.
 area=read(root/'areas.json');tabla_piel=read(root/'piezas.json')
 existe=Counter();estados={}
 for k in 'ms':
  validos=Counter();tamanos=Counter();abajo={};cambios=Counter()
  with zipfile.ZipFile(root/'piel.zip')as f:
   assert set(f.namelist())==set(tabla_piel)
   for j in range(32):
    iz=None
    for i in range(32):
     n=capa(i,j,k);src=recurso(n);data=f.read(n)if n in tabla_piel else src
     if n in tabla_piel:
      t=tabla_piel[n];assert code(src)==t['base'] and code(data)==t['resultado'] and t['resultado']!=t['base']
      existe[k]+=1
     tipo,ofs,hd,mips=extraer(data);bs=8 if k=='s'else 16
     b=[np.frombuffer(mips[l][3],dtype='B').reshape(128>>l,128>>l,bs)for l in levels]
     for l,a in enumerate(b):
      x=len(a)//4
      if iz is not None:
       assert np.array_equal(a[:,:x],iz[l]),(k,i,j,l,'E')
       validos[l]+=x*len(a)
      if i in abajo:
       assert np.array_equal(a[:x],abajo[i][l]),(k,i,j,l,'S')
       validos[l]+=x*len(a)
     iz=[z[:,-len(z)//4:].copy()for z in b];abajo[i]=[z[-len(z)//4:].copy()for z in b]
     old=extraer(src)[3]
     assert all(x[3]==y[3]for x,y in zip(mips[len(levels):],old[len(levels):]))
     prev=nucleo(old[0][3],512,bs)
     delta=np.any(prev!=b[0][16:-16,16:-16,:],axis=2)
     cambios['bloques']+=int(delta.sum())
     if delta.any():
      a0=np.array(dds(old[0][3],512,512,tipo))
      post=np.array(dds(mips[0][3],512,512,tipo))
      assert np.array_equal(a0[:,:,3],post[:,:,3])and post[:,:,3].min()==255
      rgb=np.any(a0!=post,2)
      cambios['puntos']+=int(rgb[64:-64,64:-64].sum())
      if k=='m':assert (post[rgb,:3].sum(1)<=260).all()
     tamanos['base']+=len(src);tamanos['nuevo']+=len(data)
  assert cambios['puntos']==area['areas'][k]
  estados[k]=dict(tocadas=existe[k],bytes=tamanos,solapes_de_bloque=validos,cambios=cambios)
  print(k,estados[k],flush=True)
 save(root/'texturas.json',dict(estado=estados,fuentes=read(root/'fuentes.json'),area=area,archivo=sha(root/'piel.zip')))
if __name__=='__main__':
 root=D/sys.argv[1]
 if not (root/'piezas.json').exists():revestir(root)
 comparar(root)
