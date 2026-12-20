from corriente_final import grupos,madurez,continuidad,esquema,lugares
from perfilar_bajos import *
def medir_grupo(antes,despues):
 # Veto a puntas nuevas, y a trasladar una punta importante a la orilla contigua. Medimos también a cuatro cotas intermedias.
 peor=0.;valor=0.;stats=[];nuevos=0;ok=True
 for j,((xa,a,ia),(xb,b,ib))in enumerate(zip(antes,despues)):
  d={tuple(p):v for p,v in zip(ia,a)}
  nuevas=sum(g>60 and d.get(tuple(k),0)<=60 for g,k in zip(b,ib))
  mal=max([0.]+[g-d.get(tuple(k),0.)for g,k in zip(b,ib)if g>60])
  p=madurez(a)-madurez(b)
  if nuevas or p<-.00001 or (mal>33 if j else mal>12):ok=False
  if j==0 and ((b>90).sum()>(a>90).sum()or(b>120).sum()>(a>120).sum()or max(b,default=0.)>max(90.,max(a,default=0.)+2.)):ok=False
  valor+=(1.2 if j==0 else .19)*p
  peor=max(peor,mal);nuevos+=nuevas
  stats.append([int(sum(a>60)),int(sum(b>60)),round(p,4)])
 return ok and valor>.07,valor-.061*peor,stats
def reunir():
 finaldir=WRK/'final';finaldir.mkdir(exist_ok=True)
 assert '--caras'in sys.argv and '--cala'in sys.argv
 x=cargar();prev=x['t'];n=x['nivel'];p,_=limites(x,'completo')
 work=grupos(p);escenarios=[]
 base=sys.argv.copy()
 for opciones in [('--suave',),('--suave','--cunas'),('--suave','--sinpico'),('--suave','--sinpico','--fino'),('--suave','--sinpico','--fino','--nomas'),('--suave','--sinpico','--fino','--nomas','--duro'),('--suave','--sinpico','--cunas')]:
  sys.argv=base+list(opciones);pasos=[]
  t,i,l=busca(x,'completo',11,False,pasos)
  assert np.array_equal(i,p)
  escenarios.append((t,pasos))
 sys.argv=base
 # Particiones sin vecindades comunes. Se elige el perfil con mejor reducción de quiebros en el conjunto.
 final=prev.copy();reg=[];decisiones=[]
 for j,g in enumerate(work):
  ant=aristas(prev,n,g)
  candidatos=[]
  for u,(post,pasos)in enumerate(escenarios):
   aft=aristas(post,n,g)
   ok,puntos,st=medir_grupo(ant,aft)
   if ok and puntos>0:candidatos.append((puntos,u,st))
  if not candidatos:continue
  puntos,u,st=max(candidatos)
  post,pasos=escenarios[u]
  final.flat[g]=post.flat[g]
  gg=set(g)
  reg.extend([e for e in pasos if e[0]in gg])
  xy=mundo(g);l=xy.min(0);r=xy.max(0)
  decisiones.append(dict(caja=[l,r],n=int(sum(prev.flat[g]!=post.flat[g])),solucion=u,perfil=st))
 print(len(work),'grupos',len(decisiones),'activados',Counter(q['solucion']for q in decisiones),flush=True)
 a,b=resultado(x,final,p)
 revisar=continuidad(reg,x,final)
 print('Constancia',len(reg),revisar,flush=True)
 delta=prev-final;ind=np.flatnonzero(delta)
 assert np.min(delta)==0 and not(np.any((prev!=final)&~x['seguro']))
 print('Delta',len(ind),np.percentile(delta.flat[ind],[0,50,95,100]),Counter(x['zona'].flat[ind]),flush=True)
 for j,((pa,ga,ar1),(pb,gb,ar2))in enumerate(zip(a,b)):
  d={tuple(a):g for a,g in zip(ar1,ga)}
  assert all(g<60 or d.get(tuple(k),0)>60 for k,g in zip(ar2,gb))
 res=dict(partidas=decisiones,opciones=len(work),activos=len(decisiones),nodos=len(ind),wm=code(prev.tobytes()),wn=code(final.tobytes()),pruebas=revisar,
     cambios=len(reg),altura_medianamax=np.percentile(delta.flat[ind],[50,100]),nuevas_puntas_60=0)
 save(finaldir/'cambios.json',res);save(finaldir/'trayecto.json',reg)
 if not (finaldir/'propuesta.npy').is_file():np.save(finaldir/'propuesta.npy',final)
 assert np.array_equal(np.load(finaldir/'propuesta.npy'),final)
 esquema({**x,'t':final},final,lugares,'acabado',marcas=False)
 return x,final,res
if __name__=='__main__':reunir()
