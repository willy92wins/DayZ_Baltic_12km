from arranques import *
from territorio import coords as altura
def construir_patio(t,tex,grado=1):
 t.mkdir(parents=True,exist_ok=True)
 yt=t/'texturas';yt.mkdir(exist_ok=True)
 for p in (tex/'texturas').glob('*.png'):
  if p.stem.split('_')[0]not in ('muelle','viajero'):continue
  q=yt/p.name
  if not q.exists():q.hardlink_to(p)
  assert sha(q)==sha(p)
 assert len(list(yt.glob('*.png')))==10
 data=dict(atlas={'muelle':'muelle','viajero':'viajero'},caras=[],info={},contacto=[])
 for n in VIAS:
  m=ensamblar(n,grado);q=m.bundle()
  data['caras']+=q['caras']
  data['contacto']+=q['contacto']
  data['info'][n]=q['info']
  print(n,grado,len(m.faces),q['info']['tris'],flush=True)
 a,b=np.meshgrid(np.arange(-43,44,1),np.arange(-137,24,1))
 v=np.column_stack([a.ravel(),b.ravel()]);h=np.load(T/'alturas.npy',mmap_mode='r')
 p=np.column_stack([v,altura(h,xz(v))-H0])
 idx=np.arange(len(v)).reshape(a.shape)
 faces=np.column_stack([z.ravel()for z in [idx[:-1,:-1],idx[:-1,1:],idx[1:,1:],idx[1:,:-1]]])
 data['terreno']=(p.round(4).tolist(),faces.tolist())
 data['estacion']=tex.name if (tex/'Moskovski.blend').exists()else 'arte03'
 put(t/('nivel%d.json'%grado),json.dumps(data,ensure_ascii=False,separators=(',',':')).encode('utf-8'))
 put(t/'patio.json',enc(data['info']))
if __name__=='__main__':construir_patio(T/sys.argv[1],T/sys.argv[2],int(sys.argv[3])if len(sys.argv)>3 else 1)
