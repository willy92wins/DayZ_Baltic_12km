"""Entrega de plaza. Cruza el ZIP abierto, los modelos, la visita y las imágenes de la galería."""
from entregar_plaza import *
def ficha(p):
 return dict(sha256=sha(p),bytes=p.stat().st_size)
def sesion(n):
 v=read(E/n/'prueba.json')
 c=v['cierre'];t=v['prueba']
 assert v['run']==c['run_id'] and c['run_retired'] and c['graceful'] and c['exit_metrics_valid']
 assert {x['role']for x in c['roles'] if x['termination_line']}=={'client','server'}
 assert v['servidor']['complete'] and v['servidor']['script_errors']==0
 assert v['liberado'] and not v['propio_activo'] and v['estado']=='none'
 assert v['prueba']['estado'] in ('IDA_Y_VUELTA','SOLO_FOTOS')
 if v['prueba']['estado']=='IDA_Y_VUELTA':
  assert t['hitos']==24 and t['salud_min']==100 and t['sin_recolocacion']and len(t['negativos'])==7
 assert v['terminal']=='END;'+str(len(v['imagenes']))
 for k,a in v['imagenes'].items():assert sha(E/n/'fotos'/(k+'.jpg'))==a['sha256']
 return dict(visita=n,paquete=v['mapa'],mundo=v['mundo'],run=v['run'],recibo='CLEAN_TERMINAL',fotos=len(v['imagenes']),cierre=c['stop_method'],cierre_ordenado=c['graceful'],fin=v['terminal'],trabajo=v['job'],ruta=t,prueba=sha(E/n/'prueba.json'),traza=sha(E/n/'traza.json')if t['estado']=='IDA_Y_VUELTA'else None,carga=read(E/n/'carga.json'),liberado=v['liberado'])
def manifiesto(root):
 final=destino(root)
 m=read(root/'Baltic-Moskovski.json')
 ed=read(E/'edicion.json')
 material=read(E/'entrega.json')
 v=read(E/'ensayo.json')
 reg=read(E/'registro.json')
 hit=read(final/'Baltic-Hitos.json')
 foto=read(OUT/'fotos.json')
 obra=read(E/'apoyos.json')
 comp=read(E/'comparacion.json')
 tomas=read(E/'tomas.json')
 visits=[sesion(z['nombre'])for z in tomas['series']]
 assert v['run'] in [s['run']for s in visits] and visits[-1]['paquete']==m['mapa']
 assert all(x['mundo']==m['mundo']and x['paquete']==m['mapa']for x in visits)
 assert m['mapa']==ed['mapa']==v['mapa']==hit['mapa']==foto['mapa']==material[m['fichero']]['sha256']
 assert m['mundo']==ed['mundo']==v['mundo']==hit['mundo']==m['terreno']['wrp']
 assert v['addons']==m['archivos'] and m['padre']==MAP and m['actualiza']==MAP
 assert m['malla_sin_regenerar'] and m['malla']==MADRE['malla'] and not m['malla_corresponde_a_este_mundo']
 assert reg==obra['inventario']and read(IN/'Baltic-Hitos.json')['lotes']==hit['lotes']
 assert hit['registro_m01']==read(IN/'Baltic-Hitos.json')['registro_m01']
 assert hit['integrados']==['M01'] and set(hit['reservados_en_esta_rama'])=={'U01','B01','U02'}
 assert ed['sha']==material[ed['fichero']]['sha256'] and ed['sha_modulo']==material[ed['modulo']]['sha256']
 rev=read(OUT/'Estudio/revision.json')
 assert rev['artifact']['sha256']==material['Plaza.blend']['sha256']and Path(rev['artifact']['path'])==final/'Plaza.blend'
 assert rev['visual_assessment']['status']=='accepted' and len(rev['views'])==10
 assert rev['views']==read(OUT/'Estudio/estudio.json')['views']
 assert all(foto['archivos']['Estudio/'+a['path']]==a['sha256']for a in rev['views'])
 assert len(set(foto['archivos'].values()))==len(foto['archivos'])==29
 assert len(foto['pares'])==4 and set(foto['pares'])==set(comp)
 for k,q in tomas['fotos'].items():
  assert len(k)==3 and foto['archivos']['DayZ/'+k+'.jpg']==q['sha256']==sha(OUT/'DayZ'/(k+'.jpg'))
  assert q==read(E/tomas['fuentes'][k]/'prueba.json')['imagenes'][k]
 assert all(foto['archivos']['antes/'+k+'.jpg']==q['sha256']for k,q in comp.items())
 for key,entry in material.items():
  p=final/key
  assert p.is_file()and p.stat().st_size==entry['bytes']and p.parent==final
 r=m['pbo'][PBO]
 assert m['terreno']['objetos']==MADRE['terreno']['objetos']+23 and m['terreno']['movidos']==0
 anteriores=MADRE['cambios']
 cambiadas={k:v for k,v in r['recursos'].items()if k not in r['agregados']}
 assert len(cambiadas)==5 and len(r['agregados'])==12
 change=dict(anterior=MAP,entrega=m['mapa'],iguales=anteriores['iguales'],sin_cambio_en_principal=r['conservados'],actualizados=cambiadas,nuevos={k:r['recursos'][k] for k in r['agregados']},eliminados=[],comunes={k:h for k,h in anteriores['comunes'].items() if k!=WRP},capas=read(E/'capas.json'),simulacion=anteriores['simulacion'])
 assert all(m['archivos'][k]==h for k,h in change['iguales'].items())
 assert change['comunes']=={NM:m['malla'],'config.bin':sha(DAT/'config.bin')}
 a=dict(m,estado='Plaza, accesos y entorno de la estación M01 integrados y fotografiados en DayZ',cambios=change,edicion_que_sustituye=MADRE['edicion'],probado_en_servidor=True,probado_en_cliente=True,
  exterior=MADRE['exterior'],capas=MADRE['capas'],entorno=dict(registro=reg,planta=read(E/'pasos.json'),suelo=change['capas'],obra=hit['entorno_m01'],juntas=read(E/'contacto_verde.json')),
  edicion=ed['sha'],archivo_edicion=ed['fichero'],edicion_bytes=ed['bytes'],edicion_anterior=ed['anterior'],edicion_contrastes=ed['contrastados'],
  modulo=ed['modulo'],sha_modulo=ed['sha_modulo'],carpeta=final.as_posix(),material_entrega=material,
  ultima_visita=visits[-1],visitas=visits,imagenes=[o['id']for o in foto['detalle']if o['g']=='DayZ'],visor=(OUT/'index.html').as_posix(),galeria=dict(archivo='Baltic-Fotos.zip',firmas='SHA256SUMS.txt',indice=ficha(OUT/'fotos.json'),portada=ficha(OUT/'index.html'),revision=ficha(OUT/'Estudio/revision.json')),
  alcance='Entorno M01 desde d95adf91. Edificio, reloj y cabecera sin cambios. Acceso oeste, plaza y andén recorridos con el personaje. Ramas de acera y quiosco y curvas para vehículos medidas en geometría compilada. Sin regenerar malla de IA.',
  registro=MADRE['registro'],reloj=MADRE['reloj'],solares=hit['reservados_en_esta_rama'],conduccion_repetida=False,barca_repetida=False,medidos_fps_presentados=False,interaccion_puertas_probada=False,economia_integrada_en_esta_fase=False)
 nombre='Baltic-Moskovski.json'
 for path in (R,OUT,final):save(path/nombre,a)
 assert sha(R/nombre)==sha(OUT/nombre)==sha(final/nombre)
 print('Acta',sha(R/nombre),visits[-1]['run'],flush=True)
def cerrar(root):
 destino_local=destino(root)
 reporte=E/'galeria.json'
 if not reporte.exists():put(reporte,(Z/'galeria02/galeria.json').read_bytes())
 informe=read(reporte)
 assert informe['archivos']==29 and informe['pares']==4 and informe['enlaces']==3 and informe['navegacion']==[1366,390]
 assert informe['portada']==sha(OUT/'index.html')and informe['fotos']==sha(OUT/'fotos.json')
 a=read(OUT/'Baltic-Moskovski.json')
 archivos=read(OUT/'fotos.json')['archivos']
 for item in ('index.html','recorrido.svg','fotos.json','Baltic-Moskovski.json','Estudio/revision.json','Estudio/inspection.json','pasos.json'):
  archivos[item]=sha(OUT/item)
 for k,h in archivos.items():
  assert (OUT/k).resolve().is_relative_to(OUT.resolve()) and (OUT/k).as_posix().startswith(OUT.as_posix()+'/')
  assert sha(OUT/k)==h,k
 album=destino_local/a['galeria']['archivo']
 if not album.exists():
  with zipfile.ZipFile(album,'x',zipfile.ZIP_STORED) as ar:
   for k in sorted(archivos):ar.write(OUT/k,k)
 with zipfile.ZipFile(album) as ar:
  assert sorted(ar.namelist())==sorted(archivos)
  for k,h in archivos.items():assert code(ar.read(k))==h,k
 m=dict(a['material_entrega'])
 for p in (destino_local/'Baltic-Moskovski.json',destino_local/'LEEME.md',album):m[p.name]=ficha(p)
 assert not any(p.name not in m and p.name!='SHA256SUMS.txt' for p in destino_local.iterdir())
 lines=''.join(m[k]['sha256']+'  '+k+'\n' for k in sorted(m))
 put(destino_local/'SHA256SUMS.txt',lines.encode('ascii'))
 put(E/'SHA256SUMS.txt',lines.encode('ascii'))
 print('Galería',len(archivos),'entradas',m[album.name],len(m),'firmas',flush=True)
if __name__=='__main__':{'manifiesto':manifiesto,'cerrar':cerrar}[sys.argv[1]](Z/sys.argv[2])
