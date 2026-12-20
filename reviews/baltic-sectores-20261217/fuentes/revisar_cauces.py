from releer_sur import *
def fundir_vertices(v):
 p=v.reshape(-1,3)
 inv=np.arange(len(p))
 for i,j in cKDTree(p).query_pairs(.000019):
  a,b=inv[i],inv[j]
  if b!=a:inv[inv==b]=a
 return p[inv].reshape(v.shape)
def entorno(root):
 informes={}
 t=np.load(root/'altura_prueba.npy');assert read(root/'wrp.json')['alturas']==code(t.tobytes())
 for k in (s13,s14):
  o=Curso(k)
  P=np.load(root/(k+'-lectura.npz'))
  g,v,a,r=[fundir_vertices(P[n]) for n in ('grava','vista','agua','gravaV')]
  assert clave(r)==clave(g)
  s,d,z,zh,bed=leer(o,t,v,a,r,.04)
  width=lambda x:np.sum(x>0,0)*.025
  info={}
  for n,m in (('visible',z),('contacto',zh)):
   w=width(m);c=m[len(d)//2]
   aislado=np.sum(np.diff((m>0).astype(int),axis=0)>0,0)
   assert min(w)>1.24 and min(c)>.14 and max(aislado)==1,(n,min(w),min(c),max(aislado))
   info[n]=dict(ancho_min=min(w),ancho_mediana=np.median(w),ancho_max=max(w),prof_min=min(c),prof_max=max(c),aislados=int(sum(aislado>1)))
  tr=arista(r);pts=(tr[:,0:1]+(tr[:,1:]-tr[:,0:1])*np.linspace(0,1,71)[None,:,None]).reshape(-1,3)
  libre=pts[:,1]-suelo(pts[:,::2],t);assert max(libre)<.0001
  ed=arista(v)
  iz=leng(ed.mean(1)[:,::2]-o.g0[0,::2])<.0004;de=leng(ed.mean(1)[:,::2]-o.g0[-1,::2])<.0004
  assert sum(iz)==sum(de)==1
  lat=ed[~(iz|de)]
  muestra=(lat[:,0:1]+(lat[:,1:]-lat[:,0:1])*np.linspace(0,1,41)[None,:,None]).reshape(-1,3)
  q=muestra[:,::2];aire=muestra[:,1]-np.maximum(suelo(q,t),Plano(r).top(q))
  assert max(aire)<.0002,(k,max(aire))
  def m(n,x):return Plano(np.vstack([o.ts[n][~np.isin(o.ix[n],o.ids)],x]))
  g0=m('gravaV',r);v0=m('vista',v)
  a0=m('agua',a);g1=m('grava',g)
  y=np.linspace(-.9,.9,303);juntas=[]
  for tope in (0.,o.L):
   q=o.eje(tope)+o.eje(tope,1)*y[:,None]
   dry=suelo(q,t)
   cv=v0.top(q)-np.maximum(dry,g0.top(q));ch=a0.top(q)-np.maximum(dry,g1.top(q))
   assert min(cv)>.075 and min(ch)>.043,(k,tope,min(cv),min(ch))
   juntas.append(dict(visible=min(cv),contacto=min(ch),puntos=len(q)))
  cerca=Plano(v).dist(o.pies[:,::2],12)
  huella=suelo(o.pies[:,::2],t)-o.pies[:,1];grava=suelo(o.pies[:,::2],t)-Plano(r).top(o.pies[:,::2])
  assert min(cerca)>.50 and min(huella)>.27 and min(grava)>.055
  pos=param[k]
  camino=arco(pos)(np.linspace(.00015,pos['largo']-.00015,201)[:,None],np.linspace(-pm.ancho+.0002,pm.ancho-.0002,23)).reshape(-1,3)
  bare=np.maximum(suelo(camino[:,::2],t),Plano(r).top(camino[:,::2]))
  water=np.maximum(Plano(v).top(camino[:,::2]),Plano(a).top(camino[:,::2]))
  separa=min(camino[:,1]-bare);flota=min(camino[:,1]-water)
  assert separa>-.005 and flota>.35,(k,separa,flota)
  su=read(root/'obra.json')['objetos'][o.n];modelo,ps=leer_modelo((root/'native/output'/o.n).read_bytes())
  piso=Plano(np.array(list(caras_t(modelo.lods[3],ps[3],pm.rodar)))+o.org)
  err=max(abs(piso.top(camino[:,::2])-camino[:,1]))
  assert err<.007
  def vista(q,*args):return np.maximum(suelo(q,t),g0.top(q)),v0.top(q)
  if k==s13:x,z0,b,alto=3748,2218,69,60
  else:x,z0,b,alto=5915,1499,64,76
  croquis(o,x,z0,b,alto,.069,'control-'+k+'-base',carpeta=root)
  o.muestra=vista
  croquis(o,x,z0,b,alto,.069,'control-'+k+'-obra',carpeta=root)
  for tag in ('base','obra'):
   nm='control-'+k+'-'+tag+'.png';assert (root/nm).is_file()
  info.update(tramo_m=o.L,secciones=len(s),cortes=len(d),juntas=juntas,muestras_laterales=len(aire),margen_lateral=-max(aire),entierro_m=-max(libre),n_columna=len(huella)//4,
    agua_pie=min(cerca),anclaje=min(huella),grava_pie=min(grava),separacion=separa,tablero_agua=flota,error_tablero=err,cota_inicial=o.agua(0.).item(),cota_final=o.agua(o.L).item(),subida_max=o.agua(o.arr,1).max(),ids=o.ids)
  print(k,info['visible'],info['contacto'],separa,flota,err,flush=True)
  informes[k]=info
 save(root/'control_cauces.json',informes)
if __name__=='__main__':entorno(D/sys.argv[1])
