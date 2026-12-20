"""Mismos sombreadores y comprobador del exterior. Tamaños y ruta propios."""
from arrabal import *
from materiales_juego import IMG,KIT,CONV,DIR,aplicar,convertir,texto,mip
from materiales_juego import pareja as soporte
COLORES=('lonja','ornato','brotes')
def pareja(k):
 if k=='brotes':return DIR+'\\brotes_ca.paa',DIR+'\\brotes.rvmat'
 return soporte(k)
def convertir_mapa(p,dest):
 q=dest/(p.stem+'.paa')
 if not q.exists():
  report=aplicar([IMG,p,q])
  assert q.exists(),report
 kind=p.stem.split('_')[-1]
 reja=p.stem=='brotes_ca'
 b=q.read_bytes()
 x,z,sizes=mip(b)
 y=np.array(Image.open(p))
 esperado={'lonja':[4096,4096],'ornato':[2048,2048],'brotes':[1024,1024]}[p.stem.split('_')[0]]
 assert sizes[0]==esperado and sizes[-1]==([8,4] if esperado==[4096,2048] else [4,4]),(p,sizes)
 if not reja:assert z==('0xff05'if kind in ('nohq','ca')else '0xff01')
 # SWIZ de esta versión del conversor: X recuperado desde el complemento de A.
 if kind=='nohq':
  assert b'GGATZIWS\x04\x00\x00\x00\x05\x04\x02\x03'in b and not np.any(x[:,:,0])
  x[:,:,0]=255-x[:,:,3]
 t=y.shape[2]
 a=x[::3,::3,:t].astype('int16');r=y[::3,::3,:t].astype('int16')
 err=np.abs(a-r).mean((0,1))if not reja else np.abs(a-r)[r[:,:,3]==255].mean(0)
 if reja:assert (a[:,:,3]!=r[:,:,3]).mean()<.001
 assert max(err)<9,(p,err)
 if kind=='nohq':
  assert np.corrcoef(a[:,:,0].ravel(),r[:,:,0].ravel())[0,1]>.95
  assert np.corrcoef(a[:,:,1].ravel(),r[:,:,1].ravel())[0,1]>.87
 if kind=='ca'and not reja:assert 27<a[:,:,3].mean()<75
 print(p.name,z,len(b),err.round(2),flush=True)
 return dict(origen=sha(p),paa=code(b),bytes=len(b),mip=sizes,formato=z,error_absoluto_medio=err.round(4),media=a.mean((0,1)).round(2))
def preparar(root,suelo,resto):
 d=root/'materiales';cfg=root/'texto';img=root/'texturas'
 for p in (d,cfg,img):p.mkdir(exist_ok=True,parents=True)
 mat={};paa={};src={}
 for k in COLORES:
  source=resto if k=='ornato' else suelo
  for ext in (['ca'] if k=='brotes' else ['co','nohq','smdi','n','r']):
   a=source/'texturas'/(k+'_'+ext+'.png')
   p=img/a.name
   bb=a.read_bytes()
   put(p,bb)
   src[p.name]=code(bb)
   assert sha(p)==src[p.name]
   if ext not in ('n','r'):paa[p.stem]=convertir_mapa(p,d)
  x=cfg/(k+'.rvmat');y=d/x.name
  # El recorte de hierba lleva difusión mate, sin brillo de metal sobre el borde de las hojas.
  cfg0=texto('calado' if k=='brotes' else k)
  if k=='brotes':
   for hallado,nuevo in [
    ('ambient[]={1,1,1,1}', 'ambient[]={0.76,0.78,0.72,1}'),
    ('diffuse[]={1,1,1,1}', 'diffuse[]={0.64,0.65,0.62,1}'),
    ('specular[]={1,1,1,1}', 'specular[]={0.019,0.022,0.015,1}'),
    ('color(1,0.07,0.8,1,SMDI)', 'color(1,0.018,0.21,1,SMDI)')]:
    assert cfg0.count(hallado.encode())==1
    cfg0=cfg0.replace(hallado.encode(),nuevo.encode())
  assert b'calado' not in cfg0
  put(x,cfg0)
  if not y.is_file():convertir(x,y)
  assert y.read_bytes().startswith(b'\0raP')
  mat[k]=dict(cpp=sha(x),bin=sha(y))
 assert len(paa)==7 and len(mat)==3
 save(root/'materia.json',dict(paa=paa,mat=mat,src=src,ImageToPAA=sha(IMG),CfgConvert=sha(CONV)))
if __name__=='__main__':preparar(*(Z/s for s in sys.argv[1:4]))
