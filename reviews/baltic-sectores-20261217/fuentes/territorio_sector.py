from territorio_base import *
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.interpolate import CubicSpline,make_interp_spline
from scipy.spatial import cKDTree
ls=['Golfo occidental','Costa de Sosnovy Bor','Isla de Kotlin y Neva','Ládoga','Narva y Ust-Luga','Kingisepp','Gátchina','Mgá y Tosno','Slantsy y Gdov','Vruda y Saba','Reserva de Mshinskoye','Tigoda y Liubán','Peipus y Zhelcha','Pliussa y Kureya','Valle del Luga','Nóvgorod e Ilmen']
def sector(x,z):
 return min(max(int(x//3072),0),3)+min(max(int((12288-z)//3072),0),3)*4
def unit(u):return u/np.maximum(np.linalg.norm(u,axis=-1,keepdims=True),.0000001)
def perp(u):return np.stack([-u[...,1],u[...,0]],-1)
def leng(u):return np.linalg.norm(u,axis=-1)
def cum(q):return np.r_[0,np.cumsum(leng(np.diff(q,axis=0)))]
def equi(q,step=1.):
 q=np.asarray(q);s=cum(q);u=np.linspace(0,s[-1],1+int(np.ceil(s[-1]/step)))
 return np.stack([np.interp(u,s,z)for z in q.T],1)
def smooth(q,sigma):
 return np.stack([ndi.gaussian_filter1d(j,sigma,mode='nearest')for j in q.T],1)
with np.load(C/'situacion.npz')as g:campo={k:g[k]for k in g.files}
wt=campo['agua'];hum=campo['humedal'];rv=campo['reserva']
pend=campo['desnivel'];vial=campo['dvial'];tren=campo['dtren'];agua=campo['dagua']
bosque=campo['conifera']+campo['frondosa']
denso=ndi.gaussian_filter(bosque,1.9)
abajo=ndi.gaussian_filter(campo['tronco']+campo['matorral'],1.3)
musgo=np.load(C/'m6.npy');foto=np.load(C/'s6.npy')
viario=atlas['roads'];stops=read(F/'paradas.json')
with np.load(F/'alineacion.npz')as a:
 rail={n:{k:a[n+'_'+k] for k in ('p','n','y','s','steel')}for n in {t['line']for t in stops}}
def estaciones():
 for i,e in enumerate(stops):
  u=rail[e['line']];t=u['p'];v=u['n']*e['side']
  assert leng(t[e['index']]-e['pos'])<.01 and abs(u['y'][e['index']]-e['z'])<.01
  for k,o in [(e['start'],-1),(e['end'],1)]:
   fwd=unit(t[k+o]-t[k])
   yield i,e,k,o,t[k],v[k],fwd
def mapa():
 imagen=np.asarray(foto,dtype=float)*2.52
 campo2=ndi.gaussian_filter(h,1.)
 u,v=np.gradient(campo2)
 l=np.clip(np.exp(np.clip(.24*u-.32*v,-1,1)),.66,1.25)
 fore=np.clip(.88*denso,0,.80)
 bg=(.55*imagen+[94,86,75])*(1-fore[...,None])+fore[...,None]*np.array([35,86,64])
 bg*=l[...,None]
 bg[wt]=[95,134,158];bg[hum&~wt]=bg[hum&~wt]*.60+[24,52,54];bg[rv]=bg[rv]*.8+[16,36,19]
 return Image.fromarray(np.uint8(bg.clip(0,255)))
def rotulo(d,x,y,s,c='white',pt=14):
 f=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',pt)
 d.text((x,y),s,fill=c,font=f,stroke_width=2,stroke_fill='#132330')
def vista(im,scale=1536,ident=False):
 im=im.resize((scale,scale),Image.Resampling.LANCZOS);a=ImageDraw.Draw(im);q=12288/scale
 def xy(p):return np.rint((np.asarray(p)*[1,-1]+[0,12288])/q).astype(int).ravel().tolist()
 for e in atlas['tracks']:a.line(xy(e),'#542347',2)
 for g in atlas['existing']:a.line(xy(g),'#30382e',2)
 for e in viario:a.line(xy(e['p']),['#d7a233','#eee8da','#dbc696'][e['cat']],2)
 for j in range(0,12300,1024):
  x=round(j/q)
  a.line([x,0,x,scale],'#454f43'if j%3072==0 else '#80917d')
  a.line([0,x,scale,x],'#454f43'if j%3072==0 else '#80917d')
  for l in (0,scale//2):
   rotulo(a,x+1,l,str(j),pt=10);rotulo(a,l,x+12,str(12288-j),pt=10)
 for ii,s in enumerate(stops):
  x,y=xy(s['pos']);a.ellipse((x-3,y-3,x+3,y+3),'#f97938')
  rotulo(a,x+4,y-8,(str(ii+1)+' ' if ident else '')+s['name'])
 return im
def informe():
 salida=[]
 for k,n in enumerate(ls):
  a,b=divmod(k,4);j=np.s_[a*512:(a+1)*512,b*512:(b+1)*512]
  soil=~wt[j]
  def area(f):return round(float(np.count_nonzero(f))*36/1e6,3)
  m=dict(k=k+1,sector=n,tierra_km2=area(soil),humedal_km2=area(hum[j]&soil),reserva_km2=area(rv[j]),bosque_km2=area((denso[j]>.37)&soil),arboles=int(bosque[j].sum()),carrizos=int(campo['carrizo'][j].sum()),troncos=int(campo['tronco'][j].sum()),matorral=int(campo['matorral'][j].sum()))
  print(k+1,n[:10],m['tierra_km2'],m['bosque_km2'],m['arboles'],m['troncos'],m['carrizos'])
  salida.append(m)
 save(E/'sectores_base.json',salida)
if __name__=='__main__':
 assert len(list(estaciones()))==28
 informe()
 vista(mapa(),1368,True).save(D/'area.jpg',quality=95)
