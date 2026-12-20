from piezas import *
def rounded(p):
 a=np.array(p.exterior.coords)
 ds=np.r_[0,np.cumsum(np.linalg.norm(np.diff(a,axis=0),axis=1))]
 u=np.arange(0.,ds[-1],.035)
 def xy(k):return np.stack([np.interp(k,ds,y)for y in a.T],axis=1)
 xy0=xy(u);d,k=nearline(xy0);st=s[k]
 vals={}
 for scale in [.24,.8,1.7]:
  L=xy0-xy(u-scale);R=xy(u+scale)-xy0
  hit=(st>2)&(st<280)&(d<8)
  angle=np.degrees(np.arccos(np.clip(np.einsum('ij,ij->i',L,R)/np.maximum(1e-8,np.linalg.norm(L,axis=1)*np.linalg.norm(R,axis=1)),-1.,1.)))
  i=np.argmax(hit*angle)
  vals[str(scale)]=dict(p95=float(np.percentile(angle[hit],95)),p99=float(np.percentile(angle[hit],99)),max=float(angle[i]),donde=xy0[i].tolist(),longitud_sobre_50=float((hit&(angle>50.)).sum()*.035))
 return vals
def widths(a,h,mode):
 u=np.arange(3,279,.55);p,k,r=shapeat(u)
 cross=np.linspace(-4.4,4.4,111)
 v=(p[:,None,:]+cross[None,:,None]*k[:,None,:]).reshape(-1,2)
 Q=np.maximum(suelo(h,*v.T),heights(a.local('lechos',*domain),v))
 y=heights(a.local('laminas',*domain),v);d=(y-Q).reshape(len(u),-1)
 peak=d.max(1);m=(d>=(peak*.90)[:,None]).sum(1)*.08
 return dict(n=len(u),fondo_minimo=float(m.min()),fondo_mediana=float(np.median(m)),min_calado_maximo=float(peak.min()),profundidad_media=float(np.mean(peak)),central_minimo=float(d[:,55].min()))
def check(j,b):
 old=dbs[j];d=DB(b,j)
 a=river(old,'Z1',grid,domain);v=river(d,'Z1',g,domain)
 p0,p1=components(a)[0],components(v)[0]
 val={}
 for key,p,db,h in [('antes',p0,old,grid),('ahora',p1,d,g)]:
  parts=[q for q in components(p.buffer(-1.25)) if q.intersection(lineZ).length>2]
  val[key]=dict(giros=rounded(p),secciones=widths(db,h,j),partes_al_retirar_125cm=len(parts),centro_paso=p.buffer(-1.25).covers(sh.LineString(c[4:1110])))
 # The old coordinates mark the tips of the original gap on the now dry shoal.
 # Use both original water bodies and require a common connected component.
 ends=[sh.from_wkb(bytes.fromhex(t))for t in read(Path(os.environ['BALTIC_Z'])/'evidencia/extremos.json')['Z1'][j]]
 p=components(river(d,'Z1',g,win['Z1']))
 idx=[max(range(len(p)),key=lambda a:p[a].intersection(b).area)for b in ends]
 areas=[round(e.intersection(p[i]).area,3)for e,i in zip(ends,idx)]
 val['union_Z1']=bool(idx[0]==idx[1] and min(areas)>100)
 val['enlace']=dict(unida=val['union_Z1'],solape=areas,indices=idx,distancias=[round(e.distance(p[i]),7)for e,i in zip(ends,idx)],distancia_entre_partes=p[idx[0]].distance(p[idx[1]]))
 val['puntos_originales']={k:[p0.distance(sh.Point(m0['uniones']['Z1'][k])),p1.distance(sh.Point(m0['uniones']['Z1'][k]))]for k in ('ini','fin')}
 assert np.allclose(*np.array(list(val['puntos_originales'].values())).T,atol=.00005)
 val['cambio_isla_boca']=v.symmetric_difference(a).intersection(land).area
 assert val['cambio_isla_boca']<1.e-4
 val['area_nueva']=v.difference(a).area;val['area_retirada']=a.difference(v).area;val['saldo']=v.area-a.area
 val['isla']=v.symmetric_difference(a).intersection(islands).area
 protect=blocked(domain,fixed['humedal'])
 val['humedal']={'antes':a.intersection(protect).area,'ahora':v.intersection(protect).area}
 val['transicion']=v.symmetric_difference(a).intersection(sh.box(1423,1150,1431.,1155.62)).area
 val['charcos_en_bandas']=[k.area for k in components(v)[1:] if k.distance(lineZ)<8.]
 q=wood[:,::2];q=q[nearline(q)[0]<12]
 val['arboles_nuevos_bajo_agua']=int((sh.contains_xy(v,*q.T)&~sh.contains_xy(a,*q.T)).sum())
 q=sh.LineString(c[8:1110]);val['eje_m']=q.length
 print(j,'isla',val['isla'],'saldo',val['saldo'],'charcos',val['charcos_en_bandas'],'union',val['union_Z1'],'arboles',val['arboles_nuevos_bajo_agua'],'humedal',val['humedal'])
 for key in ('antes','ahora'):print(key,val[key]['partes_al_retirar_125cm'],val[key]['giros']['0.8'],val[key]['secciones'])
 return val
def main():
 b=dict(np.load(P/'real.npz'))
 report={'visible':check(1,b),'contacto':check(0,b)}
 diff=g!=grid
 report['terreno']=dict(nodos=int(diff.sum()),min=float(np.min(g-grid)),max=float(np.max(g-grid)),longitud=sh.LineString(c[:1137]).length,mascaras={k:int((v&diff).sum())for k,v in fixed.items()})
 save(P/'reporte.json',report)
 assert not (lock&diff).any()
 for k in ['visible','contacto']:
  v=report[k];assert v['union_Z1'] and v['ahora']['partes_al_retirar_125cm']==1 and v['ahora']['centro_paso']
  assert v['transicion']<.0001 and not v['arboles_nuevos_bajo_agua'] and v['isla']<1.10
  assert v['ahora']['secciones']['fondo_minimo']>=1.2
  if k=='visible':assert v['ahora']['giros']['0.8']['max']<40
  else:print('Contacto físico, giro máximo a 80 cm',v['ahora']['giros']['0.8']['max'],'en',v['ahora']['giros']['0.8']['donde'])
  assert v['humedal']['ahora']>=v['humedal']['antes']
if __name__=='__main__':main()
