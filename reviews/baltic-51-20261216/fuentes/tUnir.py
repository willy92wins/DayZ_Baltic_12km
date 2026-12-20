from tLeer import *
def comparar(n):
 x,z,L=focusT[n];q=.028
 dim=int(np.ceil(L/q/2))*2+1
 src=cerca(x,z,.51*L+.6)
 a,b=[scene(x,z,L,dim,fn,src)for fn in (comp,nuevaT)]
 s=a['step'];cell=s*s
 assert np.max(abs(a['t']-b['t']))==0
 beta=dict(centro=[x,z],lado=L,paso=s)
 guard=defend(x,z,L*.76)
 if not guard.is_empty:
  sh.prepare(guard)
  ix=sh.intersects_xy(guard,a['x'],a['z'])
  alt=max([abs(b[k]-a[k])[ix].max(initial=0.)for k in ('h','j')])
  beta['diferencia_protegido_m']=float(alt)
  assert alt<.00005,(n,alt)
 for nm,k,r in [('vista','w','h'),('contacto','u','j')]:
  err=np.max(abs(b[k]-a[k]));assert err<.00005,(n,k,err)
  w=a[k]>a[r]+.008;v=b[k]>b[r]+.008
  ca=edt(w)*s;cb=edt(v)*s
  dif=(w!=v);assert not np.any(v&~w)
  changes=[];seen=0
  for ar,br in [(0.,0.),(.42,.30),(.77,.54),(1.10,.83)]:
   pre,N0=ndi.label(ca>ar);post,N1=ndi.label(cb>br)
   for j in np.unique(pre[dif])if ar==0. else range(1,N0+1):
    if j==0:continue
    ix=pre==j
    if ix.sum()*cell<.30:continue
    seen+=1
    hits=np.bincount(post[ix])[1:]
    count=int((hits*cell>.18).sum())
    rat=float(hits.max(initial=0)/ix.sum())
    if count!=1 or rat<.60:changes.append([ar,int(j),count,round(rat,4),round(float(ix.sum()*cell),3)])
  beta[nm]=dict(cambio_m2=round(float(dif.sum()*cell),3),error_agua_m=float(err),areas_examinadas=seen,avisos=changes,antes=ang(a,w,x,z,L),ahora=ang(b,v,x,z,L))
  if changes:print(n,nm,'revisar',changes[:10],flush=True)
 g=beta['vista']
 print(n,g['cambio_m2'],g['antes'][:1],g['ahora'][:1],flush=True)
 return beta

def controles():
 cambios()
 if not(T/'orillasT.json').exists():
  out={}
  for k in ('ZS','ZP','SB'):
   q=comparar(k)
   for nm in ['vista','contacto']:assert not q[nm]['avisos'],(k,q[nm])
   out[k]=q
  save(T/'orillasT.json',out)
def prepararT():
 cambios();controles()
 lista=read(T/'cotejoT.json')
 assert set(lista)==set(map(str,actores))
 rec={**compS,**lista}
 assert len(rec)==229 and len(set(v['modelo']for v in rec.values()))==229
 for a,v in rec.items():
  i=int(a)
  assert v['antes']==code(data(model(i)))
  assert v['modelo']==s.nombre(i)
  p='native/output/'+Path(v['modelo']).name
  if a in lista:
   assert v['prefinal']==sha(S/p) and v['mlod']==sha(T/'project/tramos'/Path(v['modelo']).name)
  else:enlace(S/p,T/p)
  assert v['despues']==sha(T/p)
 save(T/'comparado.json',rec)
 save(T/'modificados.json',{a:r['sector']for a,r in lista.items()})
 for n in ('despeje','rodadura-L','colision-L','surcos','controlR','orlas','compatibilidad','orillasR','orlasR','compatibilidadR','orillasS','orlasS','invariantesS'):
  enlace(S/f'{n}.json',T/f'{n}.json')
 r=read(S/'invariantesS.json')
 assert sha(T/'baltic_trial.wrp')==sha(S/'baltic_trial.wrp')==r['mundo_S']
 r.update(mundo_T=r['mundo_S'],serie_T=list(lista),piezas_accesos_T={a:v['comparado_con_S']for a,v in lista.items()if 'comparado_con_S'in v})
 pins=r['piezas_identicas']
 assert r['cruces']==17 and len(pins)==121 and set(pins).isdisjoint(lista)
 for a,v in pins.items():
  assert v==(sha(T/'native/output'/Path(s.nombre(int(a))).name) if a in rec else code(data(s.nombre(int(a)))))
 cap=read(T/'capas_T.json')
 # Verificación adicional sobre la huella de las piezas que soportan los cruces.
 pts=[];xx=[]
 for name,m in cap['archivos'].items():
  assert m['origen']==code(data(name))and m['resultado']==sha(T/'project'/name)
  sec=Path(name).name.split('_')
  x,z=map(int,sec[1:3])
  for j,(o,t)in enumerate(zip(parse(data(name))[2][:2],parse((T/'project'/name).read_bytes())[2][:2])):
   n=o[0];b0,b1=[np.array(dds(b[3],n,n,0xff05))for b in (o,t)]
   row,col=np.nonzero(np.any(b0!=b1,axis=2))
   u=(col+.5)*(2**j)-64+x*384;v=12288-z*384+64-(row+.5)*(2**j)
   pts.extend(np.c_[u,v])
   if (x,z)==(23,4):xx.append(m['niveles'][j]['calzada_min_m'])
 points_geo=sh.points(np.unique(np.asarray(pts),axis=0))
 gap=100000.
 for a in pins:
  i=int(a);n=s.nombre(i)
  b=(T/'native/output'/Path(n).name).read_bytes()if a in rec else data(n)
  o=od.ODOL.from_bytes(b,strict=True)
  rd=np.vstack([triangles(i,l,lambda t:True)for l in o.lods[-3:]])
  if len(rd)==0:continue
  t=sh.box(*rd.min((0,1))[::2],*rd.max((0,1))[::2])
  gap=min(gap,float(sh.distance(points_geo,t).min()))
 print('Margen hasta cajas de cruces',gap,'Comuna',min(xx))
 assert gap>8. and min(xx)>1.5
 assert all(a[3]==0. and a[1]==a[2]for t in r['piezas_accesos_T'].values()for a in t)
 r.update(distancia_minima_centros_de_material_terrestre_a_los_cruces_m=gap,margen_calzada_comuna_m=min(xx))
 save(T/'invariantesT.json',r)
 q=read(S/'rios.json')
 q.update(antes_T=sha(S/'rios.json'),orillas_T=read(T/'orillasT.json'),cauces_T=read(T/'caucesT.json'),aportes_T=read(T/'relieve.json'),terreno_T=cap)
 save(T/'rios.json',q)
 print('Listas',len(rec),'cambios',len(lista),'anclas',len(pins))
if __name__=='__main__':prepararT()
