"""Cuaderno autocontenido, con las fotografías originales separadas en el mismo directorio."""
from base16 import *
from relatos16 import RELATOS
from indice16 import atlas,relieve
from html import escape
from PIL import Image
def anteriores():
 a=read(q.OUT/'Fotografias.json');assert a['mapa']==MP
 r=[dict(k)for k in a['fotografias']if k['mapa']==MP and 28<=int(k['toma'][1:])<=43]
 assert len(r)==22 and sum(s['estado']=='actual'for s in r)==16
 for x in r:
  f=q.OUT/x['archivo'];assert sha(f)==x['sha256']
  x.update(indice=int(x['toma'][1:])-27,tipo='Antes' if x['estado']=='actual'else 'Otra anterior',estado='anterior',esta_version=False,archivo='Anteriores/'+f.name)
  yield x,f
def nuevas(visitas):
 for vis in visitas:
  p=E/vis;v=read(p/'prueba.json');o=read(p/'orientacion.json')
  assert v['liberado']and not v['propio_activo']and v['estado']=='none'and v['cierre']['run_retired']
  for k,q in sorted(v['imagenes'].items()):
   foto=p/'fotos'/(k+'.jpg');assert sha(foto)==q['sha256']
   i=int(k[1:]);assert 28<=i<=52
   n={44:9,45:15,46:6,47:4,48:5,49:8,50:15,51:9,52:6}.get(i,i-27)
   t='Ahora'if i<=43 else 'Otro ángulo'if i<=46 else {47:'Amarres',48:'El patio',49:'Cabrestante',50:'La bajada',51:'El banco',52:'Reverso'}[i]
   yield dict(toma=k,indice=n,tipo=t,titulo=({44:'Sillamäe · Las cabinas desde tierra',46:'Begunitsy · Taquilla y pie de la cartelera',47:'Ust-Luga · Cabos del varadero y defensa de neumático',52:'Begunitsy · Los dos postes de la cartelera sobre la acera'}.get(i,o['names'][k])),mapa=v['mapa'],mundo=v['mundo'],posicion=q['pies'],objetivo=q['foco'],tamano=q['resolucion'],sha256=q['sha256'],archivo='Capturas/'+vis+'-'+k+'.jpg',visita=vis,estado='actual',esta_version=True),foto
def interfaz(lugares,actual,anteriores,plantilla,indice):
 page=(F/'cuaderno16.html').read_text('utf8')
 chips=[]
 for n,l in enumerate(lugares,1):
  item=l['fotos'][0]
  chips.append(f'<button aria-label="{n}. {escape(l["pueblo"])}"><img loading="lazy" src="{item["archivo"]}" alt="{escape(item["titulo"])}"><small>{n:02d} &nbsp; / &nbsp; {escape(l["zona"])}</small><b>{escape(l["pueblo"])}</b><span>{escape(l["titulo"])}</span></button>')
 nn=sum(len(l['fotos']) for l in lugares)
 data=json.dumps(lugares,ensure_ascii=False,allow_nan=False).replace('<',r'\u003c')
 for k,v in dict(ATLAS=indice,ESTILO=(F/'cuaderno16.css').read_text('utf8'),SCRIPT=(F/'cuaderno16.js').read_text('utf8'),VERSION=actual[:8],LUGARES='\n'.join(chips),DATOS=data,NUM=nn,ANT=anteriores,ACT=nn-anteriores).items():
  pat='@'+k+'@';assert page.count(pat)==1
  page=page.replace(pat,str(v))
 assert not re.search(r'@[A-Z]+@',page)
 outdata(plantilla,page.encode('utf8'))
def crear(caja,nativo,*visitas):
 r=T/caja;sect=T/nativo
 m=read(r/'Baltic-Entornos.json');a=read(sect/'accesos.json')
 assert a['mundo']==m['mundo']and m['padre']==MP and m['malla']==M['malla'] and len(RELATOS)==16
 antes=list(anteriores());nuevos=list(nuevas(visitas))
 assert all(p['mapa']==m['mapa']and p['mundo']==m['mundo']for p,f in nuevos)
 assert {p['toma']for p,f in nuevos}=={'V'+str(k)for k in range(28,53)}
 seen=set()
 for p,f in nuevos[::-1]:
  if p['toma']in seen:p['tipo']='Opción '+p['visita'][-2:];p['estado']='comparación'
  seen.add(p['toma'])
 todos=nuevos+antes
 assert len(set(u['sha256']for u,_ in todos))==len(todos)
 sitios=[];files=[];fotos=[]
 for u,s in todos:
  b=s.read_bytes();assert code(b)==u['sha256']
  with Image.open(io.BytesIO(b))as im:
   assert tuple(u['tamano'])==im.size and im.format=='JPEG';im.verify()
  outdata(OUT/u['archivo'],b)
  fotos.append(u);files.append(u['archivo'])
 for i,(lugar,tit,zona,txt,tip)in enumerate(RELATOS,1):
  acc=a['puntos'][i-1];assert acc['indice']==i and acc['seccion']==lugar
  pasos=acc['pasos'];p=[u for u in fotos if u['indice']==i]
  base,=[v for v in p if v['tipo']=='Ahora']
  comparables=sorted([u for u in p if not u['esta_version']],key=lambda u:math.dist(u['posicion'],base['posicion']))
  for j,u in enumerate(comparables):
   u['tipo']='Antes'if j==0 else 'Otra anterior'
  p.sort(key=lambda u:{'Ahora':0,'Antes':1,'Otro ángulo':2,'Otra anterior':4}.get(u['tipo'],3))
  assert p[0]['tipo']=='Ahora' and any(v['tipo']=='Antes'for v in p)
  plano=f'Accesos/E{i:02}.svg'
  assert (OUT/plano).is_file()
  files.append(plano)
  sitios.append(dict(plano=plano,pueblo=lugar,titulo=tit,zona=zona,texto=txt,punto=tip,pasos=len(pasos),metros=round(sum(x['largo_m']for x in pasos),1),fotos=p))
 fondo='Accesos/Relieve.png'
 assert relieve(caja,OUT/fondo)==sha(OUT/fondo)
 files.append(fondo)
 interfaz(sitios,m['mapa'],len(antes),OUT/'Galeria.html',atlas(m,sitios))
 save(OUT/'Fotografias.json',dict(mapa=m['mapa'],mundo=m['mundo'],fotos_actuales=len(nuevos),version_anterior=MP,anterior=len(antes),fotografias=fotos))
 files+=['Galeria.html','Fotografias.json']
 pack=r/'Baltic-Fotos.zip'
 if not pack.is_file():
  with zipfile.ZipFile(pack,'x')as z:
   for n in files:z.writestr(zipfile.ZipInfo(n,(2026,12,20,0,0,0)),(OUT/n).read_bytes())
 with zipfile.ZipFile(pack)as z:
  assert z.namelist()==files and all(code(z.read(n))==sha(OUT/n)for n in files)
 print('Galería',len(fotos),'fotos verificadas.',len(nuevos),'nuevas.',sha(pack))
if __name__=='__main__':crear(*sys.argv[1:])
