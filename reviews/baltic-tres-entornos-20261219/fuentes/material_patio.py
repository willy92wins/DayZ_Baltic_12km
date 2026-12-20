"""Materiales propios de las tres piezas. Reutiliza herrajes y hierbas existentes en M01."""
from solar_base import *
from materiales_juego import IMG,CONV,aplicar,convertir,texto,mip,DIR as DIR_ANTES
from revestimientos import pareja as soporte
from PIL import Image
SUB='entornos'
PREFIJO=WORLD+'/'+SUB
DIR=PREFIJO.replace('/','\\')
COLORES=('baldosa','ornato','oficios','brotes','rodera')
DIM={'baldosa':(4096,4096),'oficios':(2048,2048),'rodera':(2048,1024)}
PIEZAS={'B01':'baltic_dk_plaza','U01':'baltic_harbour_walk','U02':'baltic_logyard_apron'}
def pareja(k):
 if k in ('brotes','ornato'):return soporte(k)
 assert k in DIM
 return DIR+'\\'+k+('_ca'if k=='rodera'else'_co')+'.paa',DIR+'\\'+k+'.rvmat'
def compilar(p,dest):
 q=dest/(p.stem+'.paa')
 if not q.exists():aplicar([IMG,p,q])
 name,kind=p.stem.split('_')
 b=q.read_bytes()
 x,z,sizes=mip(b)
 with Image.open(p)as im:y=np.array(im)
 assert tuple(sizes[0])==DIM[name]and min(sizes[-1])==4
 if kind=='nohq':
  assert z=='0xff05' and b'GGATZIWS\x04\x00\x00\x00\x05\x04\x02\x03'in b and not np.any(x[:,:,0])
  x[:,:,0]=255-x[:,:,3]
 elif kind!='ca':assert z=='0xff01'
 a=x[::3,::3,:y.shape[2]].astype('int16');r=y[::3,::3].astype('int16')
 if kind=='ca':
  assert ((a[:,:,3]>127)!=(r[:,:,3]>127)).mean()<.001
  a=a[r[:,:,3]>127];r=r[r[:,:,3]>127]
 err=np.abs(a-r).mean(tuple(range(a.ndim-1)))
 assert max(err)<9,(p,err)
 if kind=='nohq':
  for i in [0,1]:assert np.corrcoef(a[:,:,i].ravel(),r[:,:,i].ravel())[0,1]>.87
 print(p.name,z,len(b),err.round(3),flush=True)
 return dict(origen=sha(p),paa=code(b),bytes=len(b),mip=sizes,formato=z,error_absoluto_medio=err.round(4))
def cocinar(pal,root):
 d=root/'materiales';cfg=root/'texto'
 for p in (d,cfg):p.mkdir(exist_ok=True,parents=True)
 mat={};paa={};src={}
 for k in DIM:
  for ext in (['ca'] if k=='rodera' else ['co','nohq','smdi','n','r']):
   a=pal/'texturas'/(k+'_'+ext+'.png')
   src[a.name]=sha(a)
   if ext not in ('n','r'):paa[a.stem]=compilar(a,d)
  x=cfg/(k+'.rvmat');y=d/x.name
  # El fondo calado de las rodadas es tierra muy mate.
  cfg0=texto('calado'if k=='rodera'else k).replace(DIR_ANTES.encode(),DIR.encode())
  for hallado,nuevo in [('color(1,1,1,1,AS)','color(0,1,1,1)'),('forcedDiffuse[]={0,0,0,0}', 'forcedDiffuse[]={0,0,0,1}')]:
   assert cfg0.count(hallado.encode())==1
   cfg0=cfg0.replace(hallado.encode(),nuevo.encode())
  if k=='rodera':
   for hallado,nuevo in [('specular[]={1,1,1,1}','specular[]={0.021,0.023,0.022,1}'),
    ('color(1,0.07,0.8,1,SMDI)','color(1,0.019,0.21,1,SMDI)')]:
    assert cfg0.count(hallado.encode())==1
    cfg0=cfg0.replace(hallado.encode(),nuevo.encode())
  else:
   for s in ('_nohq.paa','_smdi.paa'):assert (DIR+'\\'+k+s).encode()in cfg0
  assert b'calado'not in cfg0 and DIR_ANTES.encode()not in cfg0
  put(x,cfg0)
  if not y.is_file():convertir(x,y)
  assert y.read_bytes().startswith(b'\0raP')
  mat[k]=dict(cpp=sha(x),bin=sha(y))
 assert len(paa)==7 and len(mat)==3
 save(root/'materia.json',dict(paa=paa,mat=mat,src=src,ImageToPAA=sha(IMG),CfgConvert=sha(CONV)))
if __name__=='__main__':cocinar(*(Z/s for s in sys.argv[1:3]))
