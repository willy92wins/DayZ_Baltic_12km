from fronda20 import *
from scipy.spatial import cKDTree
def cambiar(o,p,razon,k):
 m=o['antes'];r=o['p'];mh=m.copy();h=alturas()[0]
 mh[9::2]+=p-r
 mh=mh.astype('<f4')
 pie=mh[9:]-np.array(GR[o['modelo']]['centro'])@mh[:9].reshape(3,3)
 final=pie[::2]
 mh[10]=m[10]+cot(final,h)-cot(r)
 d=float(np.linalg.norm(final-r))
 if np.array_equal(m,mh):return
 assert np.array_equal(mh[:9],m[:9])and np.linalg.norm(final-p)<.0008 and abs((mh[10]-m[10])-(cot(final,h)-cot(r)))<.00002
 assert terreno(r)==terreno(final)
 return dict(id=o['id'],path=N[o['modelo']],tipo=o['tipo'],uso='verde',zona=k,antes=m,matrix=mh,razon=razon,anterior=r,nuevo=final,distancia=d,clase=int(terreno(r)))
def reordenar(k,t):
 arboles,mot,aj,lim=inventario(k,t)
 ed,an,pas,net,todo=lim
 mask=sh.union_all([todo.buffer(.429),net])
 for ge in [mask,ed,net,todo,pas]:sh.prepare(ge)
 libre={i:o for i,o in arboles.items()if i not in mot}
 pendientes=sorted(mot,key=lambda i:(-arboles[i]['copa'],i))
 h=alturas()[0]
 cambios=[q for i in sorted(aj) if(q:=cambiar(arboles[i],arboles[i]['p'],['cota'],k))]
 print(k,'analizados',len(arboles),'ajustar',len(cambios),'trasladar',len(mot),'zonas',collections.Counter(int(terreno(arboles[i]['p']))for i in mot),flush=True)
 for i in pendientes:
  o=arboles[i];r=o['p'];cl=terreno(r);z0=cot(r)
  arbol=o['tipo']in('frondosa','conifera');tronco=o['tipo']=='tronco'
  assert not(cl&5),(i,mot[i],r)
  ind=cKDTree([a['p']for a in libre.values()])
  lims=sh.STRtree([a['geo']for a in libre.values()])
  test=sh.get_coordinates(o['geo'])-r
  antes=cot(test+r)-z0
  destino=None
  for a,b,n in [(1.48,10.,141),(7.,18.,272),(14.,32.,527),(29.,51.,963),(44.,64.,1412)]:
   ts=np.arange(n)*2.39996323+i*.382
   d=np.sqrt(np.linspace(a*a,b*b,n));p=r+np.stack([np.cos(ts),np.sin(ts)],1)*d[:,None]
   pts=p[(terreno(p)==cl)&(cot(p,h)>1.49)&(abs(cot(p,h)-z0)<(1.48 if b<39 else 2.45))]
   if not len(pts):continue
   pasos=r[None,None,:]+(pts[:,None,:]-r[None,None,:])*np.linspace(0,1,25)[None,:,None]
   aguas=terreno(pasos.reshape(-1,2)).reshape(len(pts),-1)
   idx=((aguas&5)==0).all(axis=1)&(ind.query(pts)[0]> (2.12 if arbol else 1.16))&(~sh.contains_xy(mask,pts[:,0],pts[:,1]))
   pts=pts[idx]
   if not len(pts):continue
   dif=cot(pts[:,None,:]+test[None,:,:],h)-cot(pts,h)[:,None]
   error=np.max(abs(dif-antes),1)
   metrica=np.linalg.norm(pts-r,axis=1)+np.abs(cot(pts,h)-z0)*2.39+error*(27 if tronco else 9)-np.minimum(ind.query(pts)[0],5.4)*1.32
   for idx in np.argsort(metrica):
    p=pts[idx];u=p-r
    if tronco and error[idx]>.149:continue
    if max(abs(dif[idx]))>.489+(.22 if arbol else .11) and error[idx]>.171:continue
    q=translate(o['geo'],*u)
    if sh.intersects(mask,q)or len(lims.query(q,predicate='dwithin',distance=.52 if arbol else .23)):continue
    v=translate(o['vista'],*u)
    if sh.dwithin(ed,v,.378)or sh.intersects(net,v)or (not arbol and sh.dwithin(todo,v,.287)):continue
    if sh.dwithin(pas,v,.09)and o['copa']<2.8:continue
    destino=p
    break
   if destino is not None:break
  if destino is None:raise ValueError((k,i,cl,o['tipo'],r,'fuera de radio'))
  registro=cambiar(o,destino,mot[i],k)
  cambios.append(registro);libre[i]=dict(o,p=destino,geo=q,vista=v)
 dist=[q['distancia']for q in cambios if q['distancia']>.002]
 if dist:print('distancias',k,np.percentile(dist,[0,50,95,100]).round(2),flush=True)
 return cambios,len(arboles)
def sector(caja,tr):
 h,d=alturas()
 cambios=[];analizados={}
 for k in CENT:
  mov,analizados[k]=reordenar(k,tr.objs);cambios.extend(mov)
 assert len({q['id']for q in cambios})==len(cambios)
 nuevos=tr.objs
 p=np.array([v['matrix'][9::2]for v in nuevos+cambios]+[v['antes'][9::2]for v in cambios])
 i,j=np.where(h!=H)
 t=np.floor(p/48).astype(int);toca=set(map(int,t[:,0]+256*t[:,1]))|set(map(int,j//8+256*((2047-i)//8)))
 caja.mkdir(parents=True,exist_ok=True)
 s=dict(toca=sorted(toca),nuevos=nuevos,cambios=cambios,terreno=code(h.tobytes()),origen=ANT['mundo'],inspeccion=analizados,cotas=d,apoyos=tr.info,piezas=LOTE,lote=sha(Z/LOTE/'piezas.json'),nodos=[[int(ii),int(jj),float(H[ii,jj]),float(h[ii,jj])]for ii,jj in zip(i,j)])
 if caja.name.startswith('verde') and int(caja.name[5:])>=4:s['control_ampliado']='amplio%02d'%(int(caja.name[5:])-1)
 save(caja/'obra.json',s)
 print(len(cambios),len(nuevos),len(toca),len(i),s['terreno'],flush=True)
 return s
if __name__=='__main__':
 t=componer();diagnostico(t);sector(Z/sys.argv[1],t)
