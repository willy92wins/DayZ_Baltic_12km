from sectores import *
import gc
# Las posiciones y la anchura del área de lectura provienen de las tomas de X.
# Leer las caras visibles del ODOL resultante sin utilizar las alturas de fabricación.
@lru_cache(16)
def lectura(v,i):
 row=read(D/v/'piezas.json').get(str(i))
 if not row:return None
 f=D/v/'native/output'/Path(row['modelo']).name
 assert sha(f)==row['despues']
 a=od.ODOL.from_bytes(f.read_bytes(),strict=True);assert not a.lod_errors
 t=a.lods[0]
 g,k=selector(t,np.asarray([xyz(pt)for pt in t.vertices])@pose(i)[:3]+pose(i)[3])
 return g[(k>1)&(k<8)]
muestras=[
 ('Zhelcha_E',1429.771,1148.684,5.73,[16830688,16817686]),
 ('Zhelcha_O',1426.329,1149.473,3.98,[16830688,16817686]),
 ('Tigoda',11275.809,6562.613,2.38,[16831524]),
 ('Kureya',5881.771,1238.413,9.33,[16826258,16826259])]
def revisar(n,x,z,L,ids,vd='Y'):
 N=int(np.ceil(L/.006)) if n!='Kureya'else 830
 d=mesa(x+.00081,z+.00093,L,N,False)
 X,Z=d['X'],d['Z'];y=d['terra'];w=d['w']
 if n.startswith('Zhelcha'):
  foco=(abs(y-w)<.066)&(d['g']<=y+.0002)&(abs(X-x)<.86)&(abs(Z-z)<.44*L)
 elif n=='Tigoda':
  foco=(w>y+.05)&(d['g']<=y+.0002)&(np.hypot((X-x)/.68,(Z-z)/.76)<1)
 else:foco=(abs(X+Z-7120.)<.30)&(d['g']<=y+.0002)&(abs(X-x)<3.8)&(w<y)
 assert foco.sum()>450
 vals=[];errores=[]
 for v in ('X',vd):
  H=d['h'].copy()
  for i in ids:
   g=lectura(v,i)
   if g is None:continue
   ix=clip(g,d['x'],d['z'],L*.5+.02)
   H=np.maximum(H,raster(g[ix],d['x'],d['z'],d['st'],N))
  raw=(H-y)<.0008
  visible=float(raw[foco].mean()*100)
  vals.append(visible)
  errores.append(int(np.count_nonzero((w>d['h'])!=(w>H))))
 print(n,'grava de base expuesta X y '+vd,'%.2f -> %.2f %%'%tuple(vals),'variaciones de costa',errores,flush=True)
 assert not errores[-1]and vals[-1]<vals[0]*.45
 return dict(punto=n,centro=[x,z],paso_m=d['st'],muestras=N*N,banda=int(foco.sum()),terreno_expuesto_pct=dict(zip(('X',vd),vals)),diferencias_de_costa=errores)
if __name__=='__main__':
 v=sys.argv[1] if len(sys.argv)>1 else 'Y'
 out=[]
 for p in muestras:
  out.append(revisar(*p,v));gc.collect()
 save(D/v/'juntas.json',out)
