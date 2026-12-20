from distribucion import *
from lectura_fotos import primera,segunda,tercera,cuarta,quinta,sexta,septima,octava,novena,decima,sectores
src=Path(__file__).parent
versiones={'B':'Primera visita','D':'Segunda visita','E':'Tercera visita','G':'Cuarta visita','H':'Quinta visita','I':'Sexta visita','J':'Séptima visita','K':'Octava visita','L':'Novena visita','M':'Décima visita','N':'Undécima visita','O':'Duodécima visita'}
def embed(b,mime='jpeg'):return 'data:image/'+mime+';base64,'+base64.b64encode(b).decode()
def mini(im,w):
 im.thumbnail((w,w*9//16),Image.Resampling.LANCZOS)
 b=io.BytesIO();im.save(b,format='JPEG',quality=84,optimize=True)
 return embed(b.getvalue())
def visibles(run):
 tabla=read(D/('visita'+run)/'imagenes-locales.json')
 conf=read(D/(run+'1')/(pack+'.json'))['mapa']
 ruta={x['id']:x for x in read(D/('ruta'+run+'1.json'))}
 assert set(tabla)==set(ruta)
 return tabla,ruta,conf
def portada(root,fases,medidas):
 i='5'if(root/'llegadas5.json').is_file()else'4'
 pins=read(root/('reparto'+i+'.json'));dest=read(root/('llegadas'+i+'.json'));datos=read(root/(pack+'.json'))
 sectors=read(root/'perfiles.json')['sectores']
 for j,t in enumerate(sectors,1):
  assert t['k']==j
  t['resumen']=sectores[j-1]
 mov=read(root/'arbolado.json')
 total=dict(senda=round(sum(x['longitud_sendas_m']for x in sectors),2),arce=round(sum(x['arcenes_m']for x in sectors),2),tras=mov['traslados'],veg=mov['total'])
 carga=read(root/'rendimiento.json');perf=carga['sectores']
 assert carga['fuente']==datos['mundo']
 def comparar(d):
  v=d['hotspots']['vegetation_256m']
  return [v[t]for t in ('p50','p95','max')]
 medidas=dict(**medidas,comparativa=[comparar(u['resumen'])for u in (carga,carga['base'])])
 with np.load(root/'densidad.npz')as a:
  matrices={k:a[k].ravel().tolist()for k in ('vegetacion','caras_cerca','caras_lejos')}
 for i,c in enumerate(perf):
  for key in ('maximo','modelo_alto'):
   a=c[key];e=(12288-a['z'])//128*96+a['x']//128
   assert all(v[e]==a[k]for k,v in matrices.items()),(i,a)
  assert i+1==c['id']
 r=read(root/'wrp.json')
 tab=np.memmap(root/'baltic_trial.wrp',mode='r',dtype='u4',offset=r['offset'],shape=(r['objetos'],16))
 pos=tab[:,[11,13]].copy().view('f');veg=np.isin(tab[:,1],[int(i)for i in read(E/'especies.json')])
 ok=(pos>=0).all(1)&(pos<12288).all(1)
 total['borde']=int(np.sum(veg&~ok))
 assert total['veg']==sum(matrices['vegetacion'])+total['borde']==veg.sum() and total['borde']==124 and total['tras']==sum(t['traslados']for t in sectors)
 und={}
 if 'N'in fases:und={int(r):n for r,n in read(src/'notas_N.json').items()}
 duo={int(r):n for r,n in read(src/'notas_O.json').items()} if 'O'in fases else {}
 fotos=[];datosFoto=[]
 seen={key:visibles(key)for key in fases}
 entradas={t['visita']:{q['id']:q for q in t['puntos']}for t in read(root/'medidas.json')['visitas']}
 sitios={}
 for k in reversed(fases):
  for f in read(D/('ruta'+k+'1-sitios.json')):sitios[f['id']]=f
 for i,f in sorted(sitios.items()):
  i=f['id'];f['tomas']=[]
  for key,(img,camara,pin) in seen.items():
   if i not in img:continue
   p=Path(img[i]);b=p.read_bytes();q=camara[i]
   actual=entradas[key][i]
   assert actual['sha']==code(b)
   if not f['tomas']:f.update(p=actual['xz_medido'],mira=q['target'][::2])
   v=int(i[1:]);nota=primera[v-1]if key=='B'else {'D':segunda,'E':tercera,'G':cuarta,'H':quinta,'I':sexta,'J':septima,'K':octava,'L':novena,'M':decima,'N':und,'O':duo}[key][v]
   file=i+'-'+key+'-'+pin[:8]+'.jpg'
   with Image.open(io.BytesIO(b))as im:
    assert im.size==(1600,900)and im.format=='JPEG'
    preview=mini(im.copy(),648);thumb=mini(im.copy(),180)
   c=actual['cliente']
   assert 1+int(actual['xz_medido'][0]//3072)+4*int((12288-actual['xz_medido'][1])//3072)==f['sector']
   estado=dict(p=actual['xz_medido'],ram=c['residente_GiB'],server=actual['servidor']['residente_GiB'],s=actual['segundos'],ritmo=c.get('actualizaciones_s'),tramo=c.get('duracion_s'),parcial=c.get('pagina_incompleta',False),cerrado=key!='B')
   f['tomas'].append(dict(medida=estado,thumb=thumb,preview=preview,full=embed(b),version=versiones[key],pin=pin,file=file,nota=nota))
   datosFoto.append(dict(id=i,sector=f['sector'],titulo=f['titulo'],nota=nota,version=versiones[key],paquete=pin,archivo=file,original=p.name,sha=code(b),x=actual['xz_medido'][0],z=actual['xz_medido'][1],alternativa=actual['alternativa'],dir_x=q['target'][0],dir_z=q['target'][2]))
  assert f['tomas']
  fotos.append(f)
 assert len(fotos)==len(sitios)>=22 and len(datosFoto)==sum(len(entradas[k])for k in fases) and len(set(a['sha']for a in datosFoto))==len(datosFoto)
 copas=read(root/'copas.json')
 assert copas['suma']+copas['borde']==total['veg']and len(copas['censo'])==222
 obj=dict(copas=copas,pin=datos['mapa'],lineas=read(root/'lineas.json'),fondo=embed((root/'carta.webp').read_bytes(),'webp'),lugares=pins,entradas=dest,sectores=sectors,carga=perf,matrices=matrices,total=total,medidas=medidas,fotos=fotos)
 if root.name in('N1','O1'):
  from publicar import leer_csv
  assert datos['mapa']==read(E/('edicion-'+root.name[0]+'.json'))['mapa']
  rows=leer_csv((root/'Baltic-Carga.csv').read_bytes())
  assert len(rows)==222 and all(r['mapa']==datos['mapa']for r in rows)
  costes={r['id']+r['opcion']:[int(r[k+'_r128m'])for k in('vegetacion','caras_primer_lod','caras_ultimo_lod','caras_contacto')]+[r['limite_del_mundo_r128m']=='sí']for r in rows}
  assert set(costes)==set(copas['censo'])
  anterior=D/'M1'
  assert all(sha(root/n)==sha(anterior/n)for n in ('reparto5.json','llegadas5.json','copas.json','lineas.json'))
  obj.update(costes=costes,anterior=read(anterior/(pack+'.json'))['mapa'])
 if root.name=='O1':
  orillas=read(E/'bajadas.json')
  assert orillas['wrp']==datos['mundo']and len(orillas['puntos'])==6
  byid={u['id']:u['p']for u in pins}
  for k,o in orillas['puntos'].items():assert byid[k]==o['plano'][0]==o['referencia']
  golfo=read(E/'oleaje.json')
  assert golfo['mapa']==datos['mapa'] and golfo['mundo']==datos['mundo']
  for f in fotos:
   if f['id']in golfo['fotos']:
    assert f['p']==golfo['fotos'][f['id']]['camara'] and f['tomas'][0]['pin']==datos['mapa']
  otros=read(E/'variantes-viables.json')
  assert otros['mundo']==golfo['mundo']
  for key,val in otros['candidatos'].items():
   u=next(v for v in pins if v['id']==key)
   for opt,acceso in val.items():
    v=u if opt=='A' else u['variantes'][ord(opt)-66]
    assert v['p']==acceso['centro'] and v['enlace']==acceso['tramo'][-1]
    assert not acceso['restricciones']and acceso['fuera_del_agua_m']>1.5
    rr,tt,hh=acceso['holgura_acceso']
    if opt!='A':
     v.update(tramo=acceso['tramo'],raiz_min=rr,paso_libre=tt,ramaje=hh)
    v['disco16']=acceso['entorno']['16']
  obj.update(bajadas=orillas['puntos'],oleaje=golfo)
 tmpl=(src/'atlas.html').read_text(encoding='utf8')
 js=(src/'atlas.js').read_text(encoding='utf8')
 if 'oleaje'in obj:
  tmpl=tmpl.replace('<script id="data"',(src/'orilla.html').read_text(encoding='utf8')+'\n<script id="data"')
  js+='\n'+(src/'orilla.js').read_text(encoding='utf8')
 html=tmpl.replace('@@JSON@@',compacto(obj).replace('<',r'\u003c')).replace('@@JS@@',js)
 assert '@@'not in html
 out=root/('visor-'+fases)
 out.mkdir(exist_ok=True)
 dest=out/'Baltic-Atlas.html';dest.write_text(html,encoding='utf8')
 (out/'lista.json').write_bytes(enc(datosFoto))
 print(dest,len(datosFoto),dest.stat().st_size,total,flush=True)
 return out
if __name__=='__main__':
 root=D/sys.argv[1]
 fases=sys.argv[2]
 medidas=read(root/'medidas.json')['tarjeta']if 'D'in fases else dict(texto='Lectura preliminar',cliente=0,servidor=0)
 portada(root,fases,medidas)
