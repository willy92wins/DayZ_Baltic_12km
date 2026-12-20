from sRecalculo import *
import base64,zlib
zonas={'LYC':(3152.,4127.,32.),'MGC':(11133.,8726.,25.),'ZT':(1412.,1123.,23.),'ZP':(1426.,1147.,28.),'TI':(11279.,6556.,32.),'ORE3':(7839.,6697.,38.),'SABA':(5973.,4486.,17.),'SU':(8431.,7560.,39.),'TC':(11295.,6582.,24.),'TO':(10102.,8472.,20.),'ORE4':(9150.,6401.,25.),'VC':(5117.,5820.,24.),'ORER':(7501.,6639.,25.)}
def parts0():
 d={}
 for n in lista:
  f=actualS(n)/f'{n}.npy'
  if f.is_file():d[n]=np.load(f)
 return d
def sim(n,geoms,reso=425):
 x,z,L=zonas[n]
 extra=con_base(x,z,L*.5+.32)
 a=scene(x,z,L,reso,prev,extra)
 gg=np.vstack(list(geoms.values()))if len(geoms)else np.empty((0,3,3))
 if n=='SU':
  def modelo(i):
   f=D/f'Ssu2/geo/{i}.npz'
   if f.exists():return [v for v in np.load(f).values()]
   return prev(i)
  a=scene(x,z,L,reso,modelo,extra)
 b=a.copy()
 g=clipped(gg,x,z,L*.5+1.)
 if len(g):
  ad=raster(g,x,z,a['step'],reso)
  b.update(h=np.maximum(a['h'],ad),j=np.maximum(a['j'],ad))
 return a,b
def plano(n,gs,reso=425):
 d,b=sim(n,gs,reso)
 x,z,L=zonas[n]
 wet=d['w']>d['h']+.008
 out=edt(~wet)*d['step']
 a=np.stack([d['h'],d['w'],d['j'],d['u'],b['h'],b['j']])
 y=np.floor(np.min(d['h']))-1.
 a=np.maximum(-2,np.rint((a-y)*1000.)).astype('<i2')
 guard=defend(x,z,L*.5+1.)
 sh.prepare(guard)
 mask=sh.intersects_xy(guard,d['x'],d['z']).astype('u1')
 p0={l:[(q-x)/L+.5,(z-r)/L+.5]for l,(q,r)in lista.items()if max(abs(q-x),abs(r-z))<L*.48}
 def comp(b):return base64.b64encode(zlib.compress(b,3)).decode()
 return dict(n=reso,x=x,z=z,k=n,side=L,y=y,sites=p0,buf=comp(a.tobytes()),mask=comp(mask.tobytes()))
def crear(geom,names,folder):
 cambiar(bajo)
 folder.mkdir(exist_ok=True,parents=True)
 for name in names:
  g=json.dumps(plano(name,geom),separators=(',',':'))
  (folder/(name+'.json')).write_text(g,'utf8')
  print(name,len(g),flush=True)
if __name__=='__main__':crear(parts0(),sys.argv[1:]or zonas,S/'mapas0')
