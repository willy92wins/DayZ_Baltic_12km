from estuario import *
def medir(root):
 base=D/'saba6'
 def leer(p):
  with np.load(p/'salida.npz')as f:return {k:f[k]for k in f.files}
 a=leer(base);b=leer(root)
 cv=sd.clave
 for k in ('vista','agua','piedras'):
  assert cv(a[k])==cv(b[k])
  def crudo(t):return Counter(tuple(sorted(tuple(x)for x in q))for q in t)
  assert crudo(a[k])==crudo(b[k])
 assert cv(b['grava'])==cv(np.vstack([b['gravaV'],b['piedras']]))
 assert not cv(sd.prim()[0])-cv(b['vista']) and not cv(sd.prim()[1])-cv(b['agua'])
 t=np.load(C/'hv.npy')
 # Incluir todos los triángulos del perímetro y las dos riberas, también fuera de los encuadres de la visita.
 q,_=sd.red(4782,4824,5352,5406,.0625);d=suelo(q,t)
 def evalua(tris):
  pl=Plano(tris)
  return np.hstack([pl.top(pts)for pts in np.array_split(q,22)])
 gr0=evalua(a['gravaV']);gr1=evalua(b['gravaV'])
 h0=np.maximum(d,gr0);h1=np.maximum(d,gr1)
 cambio=h1-h0;zona=cambio>.0001
 s,n=sn(q);dn=n-curva(s)
 assert -1.e-6<cambio.min()and cambio.max()<.117
 assert np.min(np.abs(dn[zona]))>2.65 and np.sum(zona)>2000
 ck=celda(*q.T)
 control={k:int(np.sum(zona&campo[k][ck]))for k in ('navegable','humedal','reserva','apoyos','firme','tren','isla')}
 assert not sum(control.values())
 # Un borde expuesto sobre terreno sería una nueva costura aunque el muestreo de área no lo encuentre.
 p,ix=np.unique(b['gravaV'].reshape(-1,3),axis=0,return_inverse=True)
 ids=ix.reshape(-1,3);arcos,cuenta=np.unique(np.sort(np.vstack([ids[:,[j,(j+1)%3]]for j in range(3)]),1),axis=0,return_counts=True)
 borde=p[arcos[cuenta==1]]
 z0=(borde[:,0,None,:]+np.linspace(0,1,19)[None,:,None]*(borde[:,1]-borde[:,0])[:,None,:]).reshape(-1,3)
 margen=suelo(z0[:,::2],t)-z0[:,1]
 print('labio',len(borde),margen.min(),'espesor',np.percentile(cambio[zona],[0,50,100]),flush=True)
 assert margen.min()>.00001 and max(cuenta)==2
 rr=evalua(b['piedras']);y=evalua(b['vista']);yf=evalua(b['agua'])
 assert np.max(abs(y-yf)[(y>.35)&(yf>.35)])<.001
 af=read(D/'D1/ribera.json')['cambios']
 ids=np.where(leng(xz-[4793.,5386.])<29)[0];ra=xz[ids].copy()
 posiciones={m['id']:m['pos'] for m in af}
 for j,i in enumerate(ids):ra[j]=posiciones.get(ob['ids'][sel[i]],ra[j])
 giro=suelo(ra,t)
 alza=np.maximum(Plano(b['gravaV']).top(ra),giro)-np.maximum(Plano(a['gravaV']).top(ra),giro)
 assert abs(alza).max()<.00001
 paso=(s>=3.9)&(s<=21.95)&(abs(dn)<=1.02)
 gt=np.maximum(h1,rr);ant=np.maximum(h0,rr)
 assert not zona[paso].any()
 anteriores=read(base/'control.json')
 out=[]
 for c,prev in zip([.5,.55,.65,.7,.75,.80,.85,.95,1.0],anteriores,strict=True):
  assert c==prev['nivel']
  nuevo=np.maximum(y,c)>gt
  visible=np.maximum(y,c)>ant
  contacto=np.maximum(yf,c)>gt
  assert np.all(~nuevo|visible)
  m,k=ndi.label((nuevo&contacto).reshape(865,673),np.ones((3,3)));areas=np.sort(np.bincount(m.ravel())[1:])[::-1]/(16**2)
  minimo=np.minimum(np.maximum(y,c),np.maximum(yf,c))[paso]-gt[paso]
  assert min(minimo)>.23 and len(minimo)==prev['control'] and abs(min(minimo)-prev['calado'])<.00001
  assert len(np.unique(m.ravel()[paso]))==1 and m.ravel()[paso][0]>0
  assert np.max(areas[1:],initial=0)<.42
  seco=cKDTree(q[nuevo]).query([j['pos']for j in af])[0]
  assert min(seco-np.array(prev['seco']))>-.000001
  print(c,'m2',round(np.sum(nuevo!=visible)/256.,4),'principal',areas[:3],round(minimo.min(),4),flush=True)
  out.append(dict(nivel=c,partes_m2=areas,calado=minimo.min(),ancho=2.04,control=len(minimo),cambio_con_piedras_m2=np.sum(nuevo!=visible)/256.,seco=seco,anterior=prev['seco'],bajo_raiz=prev['bajo_raiz'],frente=sum(nuevo^contacto)))
 save(root/'control.json',out)
 save(root/'cambio.json',dict(entrada=base.name,grava=len(b['gravaV']),anterior=len(a['gravaV']),roca_invariable=len(b['piedras']),agua_invariable=len(b['vista']),contacto_invariable=len(b['agua']),resguardo_m=margen.min(),
      m2=zona.sum()/256.,elevacion_m=np.percentile(cambio[zona],[0,50,100]),protecciones=control,raices=len(ra),cambio_base_raiz=abs(alza).max(),distancia_al_eje_m=abs(dn[zona]).min(),nivel=out))
if __name__=='__main__':medir(D/sys.argv[1])
