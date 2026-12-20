"""Materiales compartidos por mercado, almacén y sus accesos. Exportación nativa y decodificación."""
from kingisepp import *
from materiales_juego import IMG,CONV,aplicar,convertir,texto,mip,DIR as DIR_ANTES,pareja as vidrio
from material_patio import pareja as soporte
from paleta_k import DIM
from revestir_k import LIGA,pbr,texturas
from PIL import Image
SUB='kingisepp'
PREFIJO=WORLD+'/'+SUB
DIR=PREFIJO.replace('/',chr(92))
COLORES=('ladrillo','lonja','taller','cartel','ornato','rodera','brotes','huellas','vidrio','devanado','distancia')+tuple(LIGA)
PIEZAS={'K01':'baltic_kingisepp_market','K02':'baltic_kingisepp_depot','K03':'baltic_bazaar_square','K04':'baltic_delivery_yard'}
def pareja(k):
 if k in ('brotes','ornato','rodera'):return soporte(k)
 if k=='vidrio':return vidrio(k)
 if k in LIGA:return pbr(k)[0].replace('/',chr(92)),DIR+chr(92)+k+'.rvmat'
 assert k in DIM or k in ('devanado','distancia')
 return DIR+'\\'+k+('_ca'if k=='huellas'else'_co')+'.paa',DIR+'\\'+k+'.rvmat'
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
  assert z=="0xff05" and np.abs(a[:,:,3]-r[:,:,3]).mean()<5 and abs(a[:,:,3].mean()-r[:,:,3].mean())<4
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
  for ext in (['ca'] if k=='huellas' else ['co','nohq','smdi','n','r']):
   a=pal/'texturas'/(k+'_'+ext+'.png')
   src[a.name]=sha(a)
   if ext not in ('n','r'):paa[a.stem]=compilar(a,d)
  x=cfg/(k+'.rvmat');y=d/x.name
  # La pátina usa máscara de cobertura y reflexión mínima.
  cfg0=texto('calado'if k=='huellas'else k).replace(DIR_ANTES.encode(),DIR.encode())
  for hallado,nuevo in [('color(1,1,1,1,AS)','color(0,1,1,1)'),('forcedDiffuse[]={0,0,0,0}', 'forcedDiffuse[]={0,0,0,1}')]:
   assert cfg0.count(hallado.encode())==1
   cfg0=cfg0.replace(hallado.encode(),nuevo.encode())
  if k=='huellas':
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
 assert len(paa)==13 and len(mat)==5
 rv,dz=texturas(root,texto,DIR_ANTES,DIR,convertir,sha,put)
 assert not set(mat)&set(rv)
 mat.update(rv)
 print('Referencias al juego',len(dz),'materiales',len(mat))
 save(root/'materia.json',dict(paa=paa,mat=mat,src=src,referencias=dz,ImageToPAA=sha(IMG),CfgConvert=sha(CONV)))
if __name__=='__main__':cocinar(*(Z/s for s in sys.argv[1:3]))
