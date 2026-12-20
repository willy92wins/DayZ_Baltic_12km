from vanos import *
def paso(r):
 pasoT()
 c={int(i):a for i,a in read(r/'grupo.json').items()}
 ids=sorted(tig)
 samples=[objnew(i,c[i]) if i in c else original(i)for i in ids]
 vv,gg,ww,cc=[np.vstack([v[k]for v in samples])for k in ('vista','gravaV','agua','grava')]
 q=np.array([[11450.5,6815.5],[11452.,6816.5]])
 out={}
 # Avanzar sección a sección por el centro estimado a partir del agua compilada.
 for k,t,b in [('vista',vv,gg),('contacto',ww,cc)]:
  local=t[np.linalg.norm(t[:,:,::2].mean(1)-[11445.,6814.5],axis=1)<41]
  pa=poly(local)
  parts=[u for u in getattr(pa,'geoms',[pa])if u.area>.01]
  p=sh.union_all([u.buffer(.003)for u in parts])
  x,z=np.meshgrid(np.arange(11408,11455.01,.14),np.arange(6765,6840,.05));uv=np.c_[x.ravel(),z.ravel()]
  v=lamina(t,uv);dep=v-np.maximum(suelo1(uv),lamina(b,uv))
  from scipy.ndimage import label
  a,n=label((dep>.005).reshape(x.shape))
  best=np.bincount(a.ravel())[1:].argmax()+1
  widths=(a==best).sum(0)*.05
  u=widths[widths>.0]
  r0={'secciones':len(widths),'cortes':int((widths==0).sum()),'minimo_m':float(widths.min()),'ancho_mediana':float(np.median(u)),'peor_x':float(x[0,widths.argmin()]),'partes_lamina':len(getattr(p,'geoms',[p]))}
  print(k,r0)
  out[k]=r0
 save(r/'vado-oeste.json',out)
if __name__=='__main__':paso(D/'finalR')
