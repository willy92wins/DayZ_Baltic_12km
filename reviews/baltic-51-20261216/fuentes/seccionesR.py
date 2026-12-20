from riosR import *
from verRiosR import incluye
from krR2 import complemento,zones as zonasT
from cauceR import cambiar,bajo,newIds,trazado
import base64,zlib
PROFILES=D/'R/perfiles'
def encode(a,height):
 h=a['h'];w=a['w'];wet=w>h+.008
 def quant(g):
  q=np.round((g-height)*1000)
  assert q.min()>-32768 and q.max()<32768
  return q.astype('<i2')
 h0=quant(h);w0=quant(np.where(wet,w,h));w0[~wet]=-32768
 meas=np.stack((h0,w0))
 b=meas.tobytes()
 assert np.array_equal(w0!=-32768,wet)
 assert np.max(abs(h0/1000.+height-h))<.000501
 comp=zlib.compress(b,6)
 assert zlib.decompress(comp)==b
 return base64.b64encode(comp).decode('ascii'),code(b)
def decide(k,a,b,side):
 n=a['x'].shape[0];dy,dx=np.indices((n,n));scale=side/n
 def mask(v):return v['w']>v['h']+.008
 w0=mask(a);w=mask(b)
 def point(i,j):return [float(round(j/(n-1),5)),float(round(i/(n-1),5))]
 if k in ('GIRO25','BA25','KR'):
  if k=='GIRO25':c,L,r=curso25.series();s=.56*L
  elif k=='KR':
   from krR5 import trazado as kcurva
   c,L,*_=kcurva();s=.638*L
  else:c,L,*_=trazado();s=.589*L
  mid=c(s);ax=c(s,1);dr=np.array([ax[1],-ax[0]])/np.linalg.norm(ax)
  uv=lambda q:point((b['z'][0,0]-q[1])/scale,(q[0]-b['x'][0,0])/scale)
  p=[uv(mid-dr*7.0),uv(mid+dr*7.0)]
 else:
  smooth=ndi.gaussian_filter(w.astype(float),.8/scale)
  grad=np.gradient(smooth);g=np.hypot(*grad)
  delta=np.abs(b['h']-a['h'])
  score=(w0^w).astype(float)+np.clip(delta*10,0.,1.5)
  score=ndi.gaussian_filter(score,.50/scale)
  border=w&~ndi.binary_erosion(w)
  rr=((dy-n*.5)**2+(dx-n*.5)**2)/n**2
  candidates=border&(rr<.095)
  goal=(score*2+g*1.6/scale+.01)/(1+8*rr)
  if not candidates.any():candidates=(w&(rr<.105))
  if candidates.any():i,j=np.unravel_index(np.argmax(np.where(candidates,goal,-1)),goal.shape)
  else:i=j=n//2
  ang=np.arctan2(grad[0][i,j],grad[1][i,j])
  d=np.array([np.sin(ang),np.cos(ang)])
  start=np.array([i,j])
  def along(offset):
   u=start+offset*d
   for factor in np.linspace(1.,.04,65):
    v=start+(u-start)*factor
    if (v>3).all()and(v<n-4).all():return point(*v)
   raise ValueError(k)
  p=[along(-.28*n),along(.46*n)]
 assert min(min(v) for v in p)>0 and max(max(v)for v in p)<1
 return dict(p=p,antes=round(float(w0.sum())*scale**2,3),ahora=round(float(w.sum())*scale**2,3),variacion=round(float((w0^w).sum())*scale**2,3))
@lru_cache(None)
def continuo(i):
 if i not in catalog:return complemento(i)
 return geom(i,odol(i))if i in range(16828857,16828863)else prim(i)
def actual(i):return continuo(i)if i in (16828861,16828862)or i not in catalog else compiled(i)
def build():
 cambiar(bajo)
 catalog.update({int(i):r for i,r in read(D/"R25f/catalogo.json").items()})
 doc=read(D/'R/Baltic-Riberas51.json')
 zones=read(D/'R/rios.json')['zonas']
 check={i:r for i,r in read(D/'R/comparado.json').items()if int(i) in familias or int(i)in (*newIds,16826258,16826259,16820631)}
 for i,r in check.items():
  assert r['despues']==doc['modelos_leidos'][i]['despues'] and r['antes']==catalog[int(i)]['sha']
 assert len(check)==113 and sha(D/'R/rios.json')==doc['control_rios'] and doc['padre']==A['mapa']
 site={u['id']:u['title'] for u in read(O/'Baltic-Vruda-Fotos/indice.json')['items']}
 site.update(ZHEL='Zhelcha · Isla y entrada',ZEST='Zhelcha · Tramo oriental',ZLAGO='Zhelcha · Salida al lago',GIRO25='Arroyo 25b · Cauce completo')
 guide=[('GIRO25',12187.,8155.,84.,832)]
 for p in ['ZHEL','ZEST','ZLAGO','T102','T104','T101','LEMO2','SUYDA','SABA','SABAE','KUREYA','TOS1','TOS2','TOS3','ORER','ORE2','ORE3','ORE4','LY1','LY3','MGAS','VRUDA','CHIOR']:
  g=zones[p];guide.append((p,g['x'],g['z'],(g['radio']+5)*2.,480))
 assert set(x[0]for x in guide)==set(zones)|{'GIRO25'}
 guide.append(('HORMIGON',5638.,5414.,34.,480))
 site.update(AL25='Arroyo 25b · Unión alta',BA25='Arroyo 25b · Codo bajo')
 guide.extend([('AL25',12215.,8170.,22.,520),('BA25',12158.5,8139.,23.,576)])
 guide.append(('KR',5877.25,1236.2,33.,552))
 site['KR']='Kureya · Afluente'
 out=[];PROFILES.mkdir(exist_ok=True)
 for k,x,z,side,n in guide:
  if (PROFILES/(k+'.json')).exists():
   data0=read(PROFILES/(k+'.json'))
   assert data0['n']==n and data0['x']==x and data0['z']==z and data0['side']==side
   out.append({f:v for f,v in data0.items()if f not in ('g0','g1')})
   continue
  ground[:]=h0
  both=list(range(16828857,16828863))if k in ('GIRO25','AL25','BA25')else []
  both.extend(incluye('KUREYA' if k=='KR' else k))
  if k=='KR':both.extend(set(range(16826257,16826261))|set(zonasT(x,z,side*.5+7)))
  a=scene(x,z,side,n,continuo,both)
  cambiar(bajo)
  b=scene(x,z,side,n,actual,[*extra(x,z,side),*both])
  assert np.array_equal(a['x'],b['x']) and np.array_equal(a['z'],b['z'])
  baseH=np.floor(min(a['h'].min(),b['h'].min()))
  params=decide(k,a,b,side)
  assert params['antes']>0 and params['ahora']>0
  o,p=encode(a,baseH);q,r=encode(b,baseH)
  rec=dict(id=k,title=site[k],x=x,z=z,side=side,n=n,base=float(baseH),old=p,new=r,**params)
  out.append(rec)
  save(PROFILES/(k+'.json'),dict(**rec,g0=o,g1=q))
  print(k,params['variacion'],round((len(o)+len(q))/1024),flush=True)
 save(PROFILES/'indice.json',dict(paquete=doc['mapa'],base=A['mapa'],zonas=out))
if __name__=='__main__':build()
