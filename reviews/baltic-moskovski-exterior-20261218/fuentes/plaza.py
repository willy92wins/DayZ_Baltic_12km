"""Fachada oeste. Coteja la única revisión de material contra la marcha completa."""
from reconocer import *
from fachada import recta
from lectura_paa import mip
PREVIA=EXT/'entrega03'
CAL=EXT/'panosPlaza01'
ARTE=EXT/'artePlaza01'
MATS=EXT/'matPlaza01'
FINAL=EXT/'versionPlaza01'
MARCHA='dd25af584f40146cefce48a91e385a666ea85eb8d4397dc69a80678cd843dbfe'
KEY=LOC+'/revoco_nohq.paa'
def acoplar():
 src=EXT/'panos02/texturas';dst=CAL/'texturas'
 p=ARTE/'texturas';p.mkdir(parents=True,exist_ok=True)
 def link(a,b):
  if not b.exists():b.hardlink_to(a)
  assert b.samefile(a)
 link(EXT/'arte03/nivel1.json',ARTE/'nivel1.json')
 assert {x.stem for x in dst.glob('revoco_*.png')}=={'revoco_'+k for k in ('co','nohq','smdi','n','r')}
 cambios=[]
 for f in sorted(src.glob('*.png')):
  target=dst/f.name
  if not f.name.startswith('revoco_'):link(f,target)
  elif sha(target)!=sha(f):cambios.append(target.name)
  link(target,p/f.name)
 assert len(list(dst.glob('*.png')))==57 and cambios==['revoco_n.png','revoco_nohq.png'],cambios
 print('Arte',cambios,sha(ARTE/'nivel1.json'),flush=True)
def comparar():
 from materiales_juego import preparar
 old=EXT/'mat02'
 preparar(CAL,MATS,old)
 a,b=[read(d/'materia.json')for d in (old,MATS)]
 assert a['mat']==b['mat'] and a['paa'].keys()==b['paa'].keys()
 assert [k for k in a['paa']if a['paa'][k]!=b['paa'][k]]==['revoco_nohq']
 x,y,w,h,_=recta(4);tab=[]
 for d in (old,MATS):
  raw=(d/'materiales/revoco_nohq.paa').read_bytes()
  tex,_,_=mip(raw)
  nb=tex[:,:,1].astype(np.int16)-128;na=127-tex[:,:,3].astype(np.int16)
  tab.append(np.stack((na,nb),axis=-1))
 py,px=np.where(np.any(tab[0]!=tab[1],axis=2))
 assert x<=px.min()<px.max()<x+w and y<=py.min()<py.max()<y+h
 # Paño sano a la derecha de la primera ventana, en la franja iluminada de V02.
 region=np.s_[y+362:y+650,x+634:x+730]
 def pendiente(arr):
  a=np.linalg.norm(arr[region].astype('float32'),axis=-1)/127.5
  return np.round(np.percentile(np.degrees(np.arcsin(np.minimum(a,1))),[50,90,99]),3)
 v0,v1=map(pendiente,tab)
 print('Paño oeste',v0,v1,flush=True)
 assert v1[1]<v0[1]*.83 and v1[0]>0
 save(MATS/'plaza.json',dict(entrada=MARCHA,pieza=KEY,antes=a['paa']['revoco_nohq']['paa'],despues=b['paa']['revoco_nohq']['paa'],limites=[x,y,w,h],caja=[px.min(),py.min(),px.max(),py.max()],n=len(px),region=[x+634,y+362,96,288],pendiente='P50 P90 P99 del ángulo de la normal decodificada en grados',anterior=v0,final=v1))
def contraste():
 from parentesco import comprobar,huellas
 from cabecera import VIAS
 a,b=[read(z/'Baltic-Moskovski.json') for z in [PREVIA,FINAL]]
 com=read(MATS/'plaza.json')
 assert read(E/'visita07/prueba.json')['mapa']==com['entrada']==a['mapa']==MARCHA
 assert a['archivos']==read(E/'visita07/prueba.json')['addons'] and a['mundo']==b['mundo']
 assert a['mapa']!=b['mapa'] and b['malla_sin_regenerar']
 for n in a['archivos']:
  if n!=PBO:assert a['archivos'][n]==b['archivos'][n]
 assert read(PREVIA/'registro.json')==read(FINAL/'registro.json')
 fin=comprobar(FINAL,EXT/'nativo02')
 ini=huellas(PREVIA/a['fichero'],a)
 assert ini.keys()==fin.keys() and [k for k in ini if ini[k]!=fin[k]]==[KEY]
 assert ini[KEY]==com['antes'] and fin[KEY]==com['despues']
 ident=[MODEL[len(WORLD)+1:]]+['rail/'+n+'.p3d' for n in VIAS]
 marcha=read(E/'continuidad.json')
 assert marcha['modelos']=={k:fin[k]for k in ident} and marcha['mapa']==MARCHA
 exp=dict(prueba=MARCHA,entrega=b['mapa'],mundo=b['mundo'],entrada=a['archivos'],salida=b['archivos'],pbo=PBO,entradas=len(fin),diferencias=[KEY],modelos=marcha['modelos'],cambio=com,huellas_iguales=code(enc({k:ini[k]for k in sorted(ini) if k!=KEY})))
 save(FINAL/'acabado.json',exp)
 print('Diferencia',len(fin),KEY,flush=True)
if __name__=='__main__':{'arte':acoplar,'medir':comparar,'contraste':contraste}[sys.argv[1]]()
