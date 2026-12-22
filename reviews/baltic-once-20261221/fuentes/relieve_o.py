"""Atlas portátil de las once piezas de Baltic. Lee posiciones y alturas del WRP y caras del ODOL instalado. No incrusta texturas del juego."""
import gzip,base64,re
from superficie_o import odol_real
from fusion_o import final,area
from album_o import *
from paquete_o import lote

# Tintas de la maqueta. Los nombres de material solo clasifican las superficies.
PALETA=(
 ('glass|vidrio','8bb2bb'),('aro|red$|sign|placa|reloj','b0442f'),('blue|azulejo','5e859b'),
 ('tablero','62605c'),('esfera','e6dec6'),('yellow|limon','d9b560'),('green|board$|citrus','507868'),
 ('roof_bitumen|soot|goma|fundicion|cast|plume','424b51'),('roof|metal_wave','788789'),
 ('brick|clay|maceta|terracota|reddesat','bb7655'),('wood_brown|wood_bark|leather|sustrato','775038'),
 ('wood|plank|papel|cordel|split','b7946d'),('plaster|porcela|chalk|white|linen|cal$','eee4cf'),
 ('rust|iron|metal|servicehangar','69797c'),('tiles|terrazo|mosaic','abc2bc'),
 ('concrete|mortar|mortero|stone|rock','bbb8ad'),('base$|book|lona','947862'),('.*','d4c398'))
def color(t):
 nom=Path(t).stem.lower().replace('_co','')
 c=next(v for patron,v in PALETA if re.search(patron,nom))
 return c+('72' if re.search('glass|vidrio',nom) else 'ff')
def escalar(a):
 assert np.isfinite(a).all() and np.abs(a).max()<32
 b=a.astype('<f4')
 assert np.max(abs(a-b))<.000002
 return b.tobytes()
def base(verts):
 return base64.b64encode(gzip.compress(verts,compresslevel=6,mtime=0)).decode()
def extraer(caja,caso):
 r=lote(caja);m=read(r/MAN);w=final(caso)
 q=read(area(caso)/'once.json')
 assert m['mundo']==q['mundo']==code(w.buf)
 sel=w.obj[np.isin(w.obj['ids'],[x['id']for x in q['nuevos']])]
 assert len(sel)==11
 sitios=[];ss=read(E/'acabado/superficies.json')
 assert ss['mapa']==m['mapa']
 for k,reg in zip(REFS,q['nuevos'],strict=True):
  modelo1,o=odol_real(k)
  ficha0=ficha(k)
  kk=read(carpeta(k)/'paso.json')
  row,=sel[sel['ids']==reg['id']];mx=row['matrix'].astype(float);rot=mx[:9].reshape(3,3)
  assert k==reg['ref'] and o['pbo']==m['archivos'][pref(k)+'.pbo'] and w.n[row['model']]==modelo(k)
  assert reg['sha']==o['modelo']==kk['modelo'] and np.array_equal(mx,reg['matrix'])
  assert np.max(abs(mx-np.asarray(o['pose'])))<.00075
  # Posición de los vértices relativa al origen de la plantilla, en eje E, alto, sur.
  ori=np.asarray(reg['origen_instalado'])
  def local(a):
   b=np.asarray(a)
   return np.column_stack((b[:,0],np.zeros(len(b)),b[:,1]))@rot*[1,1,-1]
  assert np.max(abs(ori-ficha0['origen']))<.00075
  l=min((x for x in modelo1.lods if x.faces and x.resolution<1000),key=lambda x:x.resolution)
  p=np.array([[v.x,v.y,v.z] for v in l.vertices])@rot+mx[9:]-ori
  p[:,2]*=-1
  n=len(p);assert n<65536
  ts=[];gr=[];visto=np.zeros(len(l.faces),np.int16)
  for s in l.sections:
   ids=s.get_face_indices(l.faces)
   visto[ids]+=1
   inicio=len(ts)
   for i in ids:
    ii=l.faces[i].vertex_indices
    assert 3<=len(ii)<=4 and min(ii)>=0 and max(ii)<n
    ts.append((ii[0],ii[1],ii[2]))
    if len(ii)==4:ts.append((ii[0],ii[2],ii[3]))
   gr.append([color(l.textures[s.texture_index]),inicio,len(ts)-inicio])
  assert np.all(visto==1)
  t=ss['modelos'][k]['niveles'][0]
  assert len(ts)==t['triangulos'] and n==t['vertices']
  data=escalar(p)+np.asarray(ts,dtype='<u2').tobytes()
  packed=base(data)
  assert gzip.decompress(base64.b64decode(packed))==data
  # Misma diagonal noroeste-sureste que el WRP. La parcela se acota visualmente en el visor.
  x0,z0=ori[0],ori[2]
  baseX=int(x0//6)*6-36;baseZ=int(z0//6)*6+42
  X,Z=np.meshgrid(baseX+np.arange(14)*6,baseZ-np.arange(14)*6)
  alturas=cot(np.stack([X,Z],2),w.h)-ori[1]
  assert np.allclose(alturas,w.h[2047-Z//6,X//6]-ori[1])
  linea=local(kk['linea'])
  linea[:,1]=np.maximum(.05,cot(linea[:,::2]*[1,-1]+ori[::2],w.h)-ori[1]+.05)
  ancho,prof=ficha0['ancho'],ficha0['fondo']
  sitios.append(dict(ref=k,lugar=reg['lugar'],titulo=reg['nombre'],id=reg['id'],origen=ori.round(4).tolist(),giro=ficha0['giro'],
   frente=ficha0['frente'],ancho=ancho,fondo=prof,dim=[float(p[:,1].min()),float(p[:,1].max())],
   color=round(t['porcentaje'],1),vertices=n,caras=len(ts),malla=packed,grupos=gr,paso=linea.round(4).tolist(),
   parcelas=[baseX-x0,z0-baseZ,alturas.ravel().tolist()],
   luz=[v['luz']for v in kk['pasos']],nota=NOTA[k],distancia=round(kk['recorrido'],1)))
  print(k,reg['id'],n,len(ts),len(packed),flush=True)
 return dict(mapa=m['mapa'],mundo=m['mundo'],sitios=sitios)
def componer(caja,salida,estados):
 assert re.fullmatch('maqueta[0-9]{2}|final',salida)
 r=lote(caja)
 met=read(r/MAN)
 data=read(T/'visuales01'/'atlas-cotas.json')
 assert data['mapa']==met['mapa'] and data['mundo']==met['mundo']
 html=(F/'atlas_o.html').read_text('utf8')
 fotos=probadas(met,estados)
 assert len(fotos)==(44 if salida=='final' else 0)
 for s in data['sitios']:
  k=s['ref'];s['fotos']=[]
  if fotos:
   for j in range(4):
    x=fotos[clave(k,j)];b=original(k,x)
    assert b.startswith(b'\xff\xd8')and x['px']==[1600,900]and code(b)==x['sha256']
    # El validador ha confirmado los pies en el log. La marca emplea el centro planeado para evitar la cuantización de los registros.
    assert len(x['pies'])==len(x['foco'])==3 and np.isfinite(x['pies']+x['foco']).all()
    origen=np.asarray(s['origen'])[::2]
    en_planta=lambda a:((np.asarray(a)[::2]-origen)*[1,-1]).round(4).tolist()
    a0=en_planta(x['pies']);a1=en_planta(x['foco'])
    assert np.linalg.norm(np.subtract(a0,a1))>.2
    s['fotos'].append([x['foto'],x['nombre'],base64.b64encode(b).decode(),a0,a1])
 for nm,val in [('@@MAPA@@',fondo()),('@@FICHAS@@',json.dumps(data,ensure_ascii=False,allow_nan=False,separators=(',',':')).replace('<','\\u003c'))]:
  assert html.count(nm)==1
  html=html.replace(nm,val)
 assert '@@'not in html and 'src="http'not in html
 out=r/'Baltic-Atlas.html' if salida=='final'else T/'visuales01'/(salida+'.html')
 poner(out,html.encode('utf8'))
 print(out,sha(out),out.stat().st_size)
if __name__=='__main__':
 if sys.argv[1]=='malla':guardar(T/'visuales01'/'atlas-cotas.json',extraer(*sys.argv[2:]))
 elif sys.argv[1]=='visor':componer(sys.argv[2],sys.argv[3],sys.argv[4:])
 else:raise ValueError(sys.argv[1])
