from piezas import *
pair=[DB(dict(np.load(P/'real.npz')),j)for j in range(2)]
def spans(w,mid,reach):
 interior=w.buffer(-reach)
 across=[p for p in components(interior) if all(sh.contains_xy(p,*point) for point in mid)]
 return bool(across)
def statsline(w):
 p=components(w.buffer(.002).buffer(-.004).buffer(.002))[0]
 xy=np.array(p.exterior.coords);ar=np.r_[0,np.cumsum(np.linalg.norm(np.diff(xy,axis=0),axis=1))]
 u=np.arange(0.,ar[-1],.035)
 def at(k):return np.stack([np.interp(k,ar,y)for y in xy.T],axis=1)
 m=at(u);d,b=nearC(m)
 ok=(d<7.7)&(m[:,0]>11319.5)&(m[:,1]>6694.)&(m[:,1]<6772)
 res={}
 for scale in [.55,1.3]:
  L=m-at(u-scale);R=at(u+scale)-m
  angle=np.degrees(np.arccos(np.clip(np.einsum('ij,ij->i',L,R)/np.maximum(1e-8,np.linalg.norm(L,axis=1)*np.linalg.norm(R,axis=1)),-1.,1.)))
  i=np.argmax(angle*ok)
  res[str(scale)]=dict(p95=np.percentile(angle[ok],95),max=angle[i],metros_sobre_50=float((angle[ok]>50).sum()*.035),peor=m[i])
 return res
def normalized(w):
 return w.buffer(.00015).buffer(-.00015)
def check():
 d=pair[1].db
 changed=(grid!=g)
 cover={k:int((f&changed).sum())for k,f in fixed.items()}
 assert not any(v for k,v in cover.items() if k!='firme')
 t=d['grava'][np.isin(d['gravaid'],idxP)]
 proj=sh.polygons(t[:,:,::2])
 foot_area=float(sh.area(sh.intersection(proj,blocked15)).sum())
 assert foot_area==0.
 # Read every terrain triangle at the footings and approaches and verify all three heights.
 was=terrain(grid,*area);now=terrain(g,*area)
 hit=sh.intersects(sh.polygons(was[:,:,::2]),blocked15)
 assert np.array_equal(was[hit],now[hit]) and np.array_equal(Y(feet()[:,::2]),H(feet()[:,::2]))
 res=dict(terreno=dict(nodos=int(changed.sum()),mascaras=cover,triangulos_fijos=int(hit.sum()),bases_m2_alteradas=foot_area,apoyos=int(len(sh.get_parts(foundation))),grava=len(t),minima=g[changed].min(),bajada_maxima=(grid-g).max(),subida_maxima=(g-grid).max()),eje_m=track.length)
 print(res['terreno'])
 for j,tag in enumerate(['contacto','visible']):
  db=pair[j]
  xy=c[(s>2.)&(s<st[-1]-1)]
  hh=heights(db.local('laminas',*area),xy)
  bed=np.maximum(Y(xy),heights(db.local('lechos',*area),xy))
  width=hh-bed
  print(tag,'eje',len(xy),width.min(),xy[width.argmin()])
  assert np.min(width)>.04
  sec=res[tag]=dict(testigos=len(xy),columna_minima=width.min(),columna_mediana=np.median(width))
  for layer,ground,scan in [('antes',grid,dbs[j]),('ahora',g,db)]:
   w=normalized(river(scan,'Z1',ground,area))
   parts=[p for p in components(w) if p.area>.002]
   rest=[p.area for p in parts[1:]]
   sect=dict(charcos_m2=rest,angulos=statsline(w),tramo=spans(w,[xy[22],xy[-10]],.4))
   sec[layer]=sect
   print(tag,layer,sect['tramo'],np.round(rest,3)[:6],[(round(v['p95'],1),round(v['max'],1),round(v['metros_sobre_50'],2))for v in sect['angulos'].values()])
  assert sec['ahora']['tramo'] and not sec['ahora']['charcos_m2']
  for code,probes in [('B',[(11424,6800),(11455,6822),(11445,6850)]),('S',[(8415,7574.5),(8434,7556),(8450,7554)])]:
   ww=normalized(sh.from_wkb((P/f'{code}{j}.wkb').read_bytes()))
   sec[code]=dict(anclas=probes,conectadas=spans(ww,probes,0),margen_04=spans(ww,probes,.40))
   assert sec[code]['conectadas'] and sec[code]['margen_04']
   print(code,sec[code]['conectadas'],sec[code]['margen_04'])
 # Independently sample both real joints transverse to their common edge, using decoded P3Ds.
 x=np.linspace(11400.95,11406.,201)
 pts=np.c_[x,6768.13+.84*(x-11403)]
 for key in ['vista','agua']:
  t=pair[int(key=='vista')].local('laminas',11404.,6768.,8.)
  z=heights(t,pts)
  print(key,'rampa',z.min(),z.max(),abs(np.diff(z)).max())
  assert z.min()>1.44 and abs(np.diff(z)).max()<.003 and abs(z[-1]-z[0]-(.25 if key=='vista' else 0))<1.e-5
  res[key+'_rampa']=dict(dt=x[1]-x[0],salto=abs(np.diff(z)).max(),inicio=z[0],fin=z[-1])
 save(P/'reporte.json',res)
if __name__=='__main__':check()
