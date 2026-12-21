"""Reparto de archivos por solar. Los ZIP son referencias de autoría. Ningún OBJ es un edificio de juego."""
from pathlib import Path
from html import escape as h
import csv, io, json, zipfile, hashlib, sys, re, math
ALT='8247bc41c6e573a95c46a3ca29c9720d4076d7ec3ffcccd358b1f2656ea69912'
REFS='TO01 KR01 PE01 SL01 SI01 PU01 NI01 VO01 SO01 GR01 AL01 GA01 LU01 NO01'.split()
VIEJOS=REFS[-3:]
PIN='5b7817d79bc827de73584295b5927c3586d421fc28cf3a8c823f56e6bbb619e5'
def sha(b):return hashlib.sha256(b).hexdigest()
def presente(p,b):
 if not p.exists():
  p.parent.mkdir(parents=True,exist_ok=True)
  with p.open('xb')as f:f.write(b)
 assert p.read_bytes()==b,p
def archivo(files,plano=False):
 b=io.BytesIO()
 with zipfile.ZipFile(b,'w')as z:
  for n,s in sorted(files.items()):
   assert n.isascii()and '..'not in n and re.fullmatch(r'[\w./-]+',n)
   zi=zipfile.ZipInfo(n,(2026,12,21,0,0,0))
   z.writestr(zi,s,compress_type=zipfile.ZIP_STORED if plano or n.endswith('.png')else zipfile.ZIP_DEFLATED,compresslevel=0 if plano else 7)
 with zipfile.ZipFile(b)as z:
  assert z.testzip()==None and len(files)==len(z.namelist())
  assert files=={s:z.read(s)for s in z.namelist()}
 return b.getvalue()
def f(v,n=2):
 if abs(v)<.5*10**-n:v=0
 return ('%.*f'%(n,v)).replace('.',',')
def m(v):return ('%g'%v).replace('.',',')
def coord(t):return ' / '.join(f(x,3)for x in t)
ESTILO="""*{box-sizing:border-box}body{background:#e5e9e3;color:#193e37;margin:0;font:16px/1.45 'Segoe UI',sans-serif}main{max-width:980px;margin:32px auto;background:#fffdf6;padding:38px 44px;border-top:6px solid #265d50}header,.medidas,.fila,footer,nav{display:flex;gap:12px;flex-wrap:wrap;justify-content:space-between;align-items:center}header,footer,.fila{border-bottom:1px solid #bbc7bd;padding-bottom:13px}header,.n,small,.ll{font-weight:bold;font-size:12px;color:#326054;letter-spacing:1.6px;text-transform:uppercase}.n{color:#994419}h1,h2,h3,p{margin:0}h1{font:normal clamp(31px,4.2vw,48px)/1.1 Georgia,serif;letter-spacing:-.7px;margin:20px 0 12px;overflow-wrap:anywhere}h2{font-size:23px;margin:25px 0 10px}h3{font-size:18px}p{margin:10px 0 14px}small,.ll{letter-spacing:.7px}b{color:#1f4940}a{color:#0e5846;text-underline-offset:4px}a:hover{color:#a3481c}a.boton{display:block;color:white;text-decoration:none;background:#255b4e;padding:10px 16px;font-weight:600;border-radius:4px}a.boton:hover{background:#164136}small{display:block;margin-bottom:3px}.medidas{background:#e3ede6;padding:16px 21px;margin:16px 0}.medidas b{font-size:18px;font-variant-numeric:tabular-nums}.perfiles{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px;margin:15px 0}.perfil,.fila{break-inside:avoid}.perfil{border:1px solid #c9d4cd;padding:16px}svg{display:block;width:100%;margin:12px 0}dl{font-size:14px;display:grid;grid-template-columns:auto auto;gap:5px;margin:9px 0 3px}dd{margin:0;font-weight:600;text-align:right;font-variant-numeric:tabular-nums}.detalle{font-size:14px;color:#415950}.fila{padding:16px 0}.fila div{flex:1;min-width:170px}.fila .dim{flex:0 0 102px;text-align:right;white-space:nowrap}strong{font-variant-numeric:tabular-nums}.marca{color:#ab4f20;font-weight:bold}nav{justify-content:flex-start;gap:14px;font-size:14px}footer{margin-top:22px;border-bottom:0;border-top:1px solid #cbcfc7;font-size:13px;padding:12px 0 0}section{break-inside:avoid}
@media(max-width:780px){main{margin:0;padding:24px}.perfiles{grid-template-columns:1fr}.fila .dim{text-align:left;flex:0 0 100%}.medidas div{min-width:100px}nav{gap:9px}dd{overflow-wrap:anywhere}.perfil{padding:12px}}
@page{size:A4;margin:13mm}@media print{body{background:white;font-size:11pt}main{margin:0;padding:5mm 1mm;max-width:none}.perfiles{grid-template-columns:repeat(2,minmax(0,1fr));gap:9px}.perfil{padding:10px}.medidas{padding:8px}.medidas b{font-size:15px}dl{font-size:11px}h1{font-size:25pt}.fila{padding:7px 0;gap:6px}.fila .dim{flex:0 0 100px}.fila .boton{color:#193e37;background:none;padding:0}h2{break-after:avoid;margin:12px 0 4px}nav{display:none}}"""
def pagina(titulo,head,action,body):
 return f'<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{h(titulo)} · Baltic</title><style>{ESTILO}</style><main><header><span>Baltic &nbsp; / &nbsp; {h(head)}</span><span class="n">{h(action)}</span></header>{body}</main></html>'.encode()
def perfil(v,i,piso):
 nom=h(v['nombre'].capitalize())
 y0=min([-.016,*v['guia'],*v['suelo']]);y1=max([0,*v['guia'],*v['suelo']])
 def y(a):return 18+(y1-a)*92/(y1-y0)
 def curva(lista):
  assert len(lista)==101
  return ' '.join('%.2f,%.2f'%(22+j*3.42,y(t))for j,t in enumerate(lista))
 a=curva(v['suelo']);b=curva(v['guia'])
 assert abs(v['guia'][0]-v['suelo'][0])<.00001
 assert abs(v['guia'][-1]-(0 if piso else v['suelo'][-1]))<.00001
 inicio=f(v['guia'][0]*100,1);final=f(v['guia'][-1]*100,1)
 sub=''.join('<dt>'+k+'</dt><dd>'+val+'</dd>'for k,val in [
  ('Paso libre',f(v['luz'])+' m'),('Recorrido',f(v['largo'])+' m'),('Pendiente máx.',f(v['paso']*100)+' %'),('Contacto lateral',f(v['extremos'][0]*100,1)+' / '+f(v['extremos'][1]*100,1)+' cm')])
 ley='Perfil desde el borde del solar hacia el interior'
 return f"""<article class="perfil"><small>0{i} &nbsp; / &nbsp; {nom}</small>
 <svg role="img" aria-label="{ley} de {nom}" viewBox="0 0 386 149" xmlns="http://www.w3.org/2000/svg"><title>{ley}</title>
 <path d="M22,18 H364 M22,64 H364 M22,110 H364" stroke="#becbc0" stroke-dasharray="3,4" fill="none"/>
 <polygon points="22,118 {a} 364,118" fill="#e2d9be"/>
 <polyline stroke="#97815a" stroke-width="2" fill="none" points="{a}"/>
 <polyline stroke="#136651" stroke-width="3.6" fill="none" points="{b}"/>
 <circle r="4.3" cx="22" cy="{y(v['guia'][0]):.2f}" fill="#b45421"/><circle r="4.3" cx="364" cy="{y(v['guia'][-1]):.2f}" fill="#136651"/>
 <g font-family="Segoe UI, sans-serif" font-size="14" fill="#22493c"><text x="22" y="139">Borde {inicio} cm</text><text x="364" text-anchor="end" y="139">Interior {final} cm</text></g></svg>
 <dl>{sub}</dl><p class="detalle">Centro local X / Y / Z<br><b>{coord(v['origen'])} m</b></p></article>"""
def hoja(q,d,files):
 k=q['id'];nom=h(q['titulo']);ci=h(q['ciudad'])
 assert d['ref']==k and all(d[n]==q[n]for n in ('ancho','fondo','ciudad'))and d['origen']==q['xyz']
 assert len(q['pasos'])==len(d['soleras'])==2
 item=lambda t,v:'<div><small>'+t+'</small><b>'+v+'</b></div>'
 dims=item('Planta total',m(q['ancho'])+' × '+m(q['fondo'])+' m')+item('Giro',m(d['giro'])+'°')+item('Centro del solar · X / Y / Z',coord(q['xyz'])+' m')
 for g,v in zip(d['soleras'],q['pasos']):
  assert g['nombre']==v['nombre']and abs(g['ancho']-v['luz'])<.00001
  assert math.dist(g['centro'],v['origen'])<.00001
  assert abs(v['union'])<.00001 and abs(min(v['extremos'])-g['intervalo'][0])<.00001
  assert all(t-k0<.00001 for t,k0 in zip(v['suelo'],v['guia']))
 hs=''.join(perfil(v,i+1,k!='AL01') for i,v in enumerate(q['pasos']))
 cats={'Encargo.md':'Encargo','Plano.png':'Plano','Solar.obj':'Terreno OBJ',q['ruta']:'Pasos OBJ','Solar.json':'Solar JSON','Cotas.json':'Cotas JSON'}
 links=''.join(f'<a href="{a}">{t}</a>'for a,t in cats.items() if a in files)
 assert all(f in files for f in ('Encargo.md','Solar.json','Solar.obj','Solar.mtl',q['ruta'],'Cotas.json'))
 nota='El centro del paso reproduce la tierra. No construir una plataforma.'if k=='AL01'else 'La rasante termina a la altura del suelo interior.'if k!='GR01'else 'El paso de rodadura discurre entre los dos extremos, paralelo al eje X.'
 estado='En curso · Actualización de apoyo'if k in VIEJOS else q['fase']
 return pagina(nom,k+' · '+ci,estado,f"""<h1>{nom}</h1>
 <div class="medidas">{dims}</div>
 <p>{h(q['notas'])}</p>
 <div class="perfiles">{hs}</div>
 <p class="detalle"><b>Lectura de los dos cortes.</b> Del borde al interior por el eje del paso. La línea verde marca la guía y la tierra queda en ocre. El punto naranja es la cota de llegada. Se amplía la altura de cada dibujo por separado. {nota}</p>
 <p><b>Encaje.</b> Importar los dos OBJ en metros, con +Y hacia arriba, sin cambiar el origen de ninguno. El frente mira hacia −Z. Las dos cotas laterales siguen el eje transversal de Cotas.json. Excluir las guías al exportar el modelo.</p>
 <nav>{links}</nav><footer><span>Baltic · Terreno {ALT[:8]}</span><span>Guía geométrica previa al modelado</span></footer>""")
def crear(raiz,dest=None):
 salida=raiz/'Atlas-c8f13dd6.zip'
 assert sha(salida.read_bytes())==PIN
 indic=[];arch={};grupos={};ejemplos={}
 with zipfile.ZipFile(salida)as z:
  g=json.loads(z.read('Umbrales.json'));tabla=g['guias']
  assert g['alturas']==ALT and set(REFS)==set(tabla)
  assert z.read('Umbrales.json')==(raiz/'Umbrales.json').read_bytes()
  csv0=z.read('Pendientes.csv')
  v0=list(csv.reader(io.StringIO(csv0.decode('utf-8-sig')),delimiter=';'))
  assert len(v0)==15 and {r[2]for r in v0[1:]}==set(REFS)
  for ref in REFS:
   q=tabla[ref];prev=ref in VIEJOS;fase=q['fase']
   pref=('En-curso/'if prev else'Solares/')+ref+'/'
   base={n[len(pref):]:z.read(n)for n in z.namelist()if n.startswith(pref)}
   if prev:
    brief=base['Encargo.md'].decode('utf-8')
    assert brief.count('Modelo por encargar')==1
    base['Encargo.md']=brief.replace('Modelo por encargar','En curso · Comprobar los dos accesos').encode('utf-8')
   else:
    with zipfile.ZipFile(raiz/('Encargo-'+ref+'.zip'))as ini:
     assert {ref+'/'+n:s for n,s in base.items()}=={n:ini.read(n)for n in ini.namelist()}
   data=json.loads(base['Solar.json'])
   assert sha(base['Solar.obj'])==q['solar']
   assert q['ruta']=='Uniones/'+ref+'.obj'
   base[q['ruta']]=z.read(q['ruta'])
   assert sha(base[q['ruta']])==q['guia']
   salida1=dict(alturas=ALT,**q)
   if ref=='GR01':salida1['rodaduras']=g['tabla']
   base['Cotas.json']=json.dumps(salida1,ensure_ascii=False,indent=2).encode()
   base['Abrir.html']=hoja(q,data,base)
   for fin in re.findall('href="([^"]+)"',base['Abrir.html'].decode()):assert fin in base
   for n in re.findall(r'^mtllib (.+)$',base['Solar.obj'].decode(),re.M):assert n.strip()in base
   paquete=archivo({ref+'/'+n:s for n,s in base.items()})
   archivo1=('En-curso/' if prev else 'Nuevos/')+ref+'.zip'
   arch[archivo1]=paquete
   indic.append(dict(ref=ref,estado=fase,nombre=q['titulo'],lugar=q['ciudad'],ruta=archivo1,sha256=sha(paquete),plano=sha(base['Abrir.html']),solar=q['solar'],pasos=q['guia']))
   tam=m(q['ancho'])+' × '+m(q['fondo'])+' m'
   grupos.setdefault(fase,[]).append(f"""<div class="fila"><div><small>{ref} &nbsp;·&nbsp; {h(q['ciudad'])}</small><h3>{h(q['titulo'])}</h3></div><strong class="dim">{tam}</strong><a class="boton" href="{archivo1}" download>Descargar {ref}</a></div>""")
   ejemplos[ref]=base
  assert list(map(len,grupos.values()))==[3,3,3,2,3]
  filas=''.join('<h2>'+h(fase)+'</h2>'+''.join(c)for fase,c in grupos.items())
  pagina0=pagina('Encargos de Baltic','Reparto de modelos','11 nuevos · 3 en curso',f"""<h1>Edificios y piezas de exterior</h1>
  <p>Envía el ZIP de cada solar a quien vaya a modelarlo. Al extraerlo, abre <b>Abrir.html</b> para ver las dos entradas, el desnivel y las medidas. Las guías OBJ sirven para ajustar la base y los pasos.</p>
  <p class="detalle">Empezaría por Tosno, Kronstadt y Peterhof. Las dos piezas exteriores son independientes. Los trabajos de Gátchina, Luga y Nóvgorod ya están en curso y solo necesitan comprobar sus apoyos.</p>
  {filas}<footer><a href="Lista.csv" download>Lista completa en CSV</a><span>San Petersburgo y el metro quedan para diseño conjunto.</span></footer>""")
  arch['Abrir.html']=pagina0;arch['Lista.csv']=csv0
  for n in re.findall('href="([^"]+)"',pagina0.decode()):assert n in arch
  arch['Archivos.json']=json.dumps(dict(alturas=ALT,encargos=indic),ensure_ascii=False,indent=2).encode()
  x=archivo(arch,True)
  print('Reparto',len(x),sha(x),len(indic),len(arch))
 if dest:
  for n,s in arch.items():presente(dest/'Reparto'/n,s)
  presente(dest/'Baltic-Reparto.zip',x)
 return ejemplos
if __name__=='__main__':
 p=Path(sys.argv[1]);arg=sys.argv[2]if len(sys.argv)>2 else ''
 ex=crear(p,p if arg=='publico'else (Path(arg)if arg else None))
 if arg and arg!='publico':
  for k,files in ex.items():
   for n,s in files.items():presente(Path(arg)/'Muestras'/k/n,s)
