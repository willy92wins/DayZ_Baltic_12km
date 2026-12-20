"""Enlaza la visita que se jugó con la edición que se entrega. Las actas internas de obra se conservan."""
from lectura_final import *
destino=archivo_destino()

def ficha(p):
 return dict(sha256=sha(p),bytes=p.stat().st_size)
def sesion(n):
 v=read(E/n/'prueba.json')
 c=v['cierre'];t=v['prueba']
 assert v['run']==c['run_id'] and c['run_retired'] and c['graceful'] and c['exit_metrics_valid']
 assert {x['role']for x in c['roles'] if x['termination_line']}=={'client','server'}
 assert v['servidor']['complete'] and v['servidor']['script_errors']==0
 assert v['liberado'] and not v['propio_activo'] and v['estado']=='none'
 assert n in (PASEO,SALA,VISITA)
 if n==PASEO:assert t['estado']=='IDA_Y_VUELTA' and t['hitos']==24 and t['salud_min']==100 and t['sin_recolocacion']
 else:assert t=={'estado':'SOLO_FOTOS'}
 assert v['terminal']=='END;'+str(len(v['imagenes']))
 sub={PASEO:'ensayo',SALA:'DayZ',VISITA:'cierre'}[n]
 for k,a in v['imagenes'].items():assert sha(OUT/sub/(k+'.jpg'))==a['sha256']
 return dict(visita=n,paquete=v['mapa'],mundo=v['mundo'],run=v['run'],recibo='CLEAN_TERMINAL',fotos=len(v['imagenes']),cierre=c['stop_method'],cierre_ordenado=c['graceful'],fin=v['terminal'],trabajo=v['job'],ruta=t,prueba=sha(E/n/'prueba.json'),traza=sha(E/n/'traza.json') if n==PASEO else None,carga=read(E/n/'carga.json'),liberado=v['liberado'])
def manifiesto():
 m=read(sector/'Baltic-Moskovski.json')
 ed=read(E/'edicion.json')
 material=read(E/'entrega.json')
 v=read(E/VISITA/'prueba.json')
 reg=read(E/'registro.json')
 hit=read(destino/'Baltic-Hitos.json')
 foto=read(OUT/'fotos.json')
 rev=read(OUT/'definitivo/revision.json')
 rel=read(E/'reloj.json')
 assert m['mapa']==ed['mapa']==v['mapa']==hit['mapa']==rel['mapa']==material[m['fichero']]['sha256']
 assert m['mundo']==ed['mundo']==v['mundo']==hit['mundo']==m['terreno']['wrp']
 assert v['addons']==m['archivos'] and m['padre']==BASE['mapa']
 assert m['malla_sin_regenerar'] and m['malla']==BASE['malla'] and not m['malla_corresponde_a_este_mundo']
 assert reg['sha']==rel['actual']==hit['registro_m01']['sha'] and reg['id']==hit['registro_m01']['id']
 assert hit['integrados']==['M01'] and set(hit['reservados_en_esta_rama'])=={'U01','B01','U02'}
 assert ed['sha']==material[ed['fichero']]['sha256'] and ed['sha_modulo']==material[ed['modulo']]['sha256']
 assert rev['artifact']['sha256']==material['Moskovski.blend']['sha256'] and Path(rev['artifact']['path'])==destino/'Moskovski.blend'
 assert rev['visual_assessment']['status']=='accepted' and len(rev['views'])==16
 assert all(foto['archivos']['definitivo/'+a['path']]==a['sha256'] for a in rev['views'])
 assert len(set(foto['archivos'].values()))==len(foto['archivos'])==61
 cambio=read(E/'cambios.json')
 assert cambio['entrega']==m['mapa'] and cambio['anterior']==m['actualiza']==PRIMERA['mapa']
 assert cambio['comunes'][WRP]==PRIMERA['mundo']==m['mundo'] and cambio['comunes'][NM]==PRIMERA['malla']
 assert len(cambio['actualizados'])==7 and len(cambio['nuevos'])==4 and not cambio['eliminados']
 visits=[sesion(n) for n in (PASEO,SALA,VISITA)]
 assert visits[-1]['paquete']==m['mapa'] and len(foto['pares'])==23
 previo=read(E/PASEO/'cambios.json')
 assert previo['entrega']==visits[0]['paquete']==foto['ensayo']!=m['mapa']
 assert previo['simulacion']==cambio['simulacion'] and previo['comunes']==cambio['comunes']
 assert previo['capas']['coinciden']==cambio['capas']['coinciden']
 assert all(vis['mundo']==m['mundo'] for vis in visits)
 assert visits[1]['paquete']==foto['sala'] and visits[2]['fotos']==6
 assert read(E/'dinteles.json')['despues']['modelo']==reg['sha']
 assert set(foto['archivos']) >= {'cierre/'+k+'.jpg' for k in v['imagenes']}
 assert foto['mapa']==m['mapa'] and foto['anterior']==PRIMERA['mapa']
 assert all(foto['archivos']['antes/'+k+'.jpg']==v['sha256']for k,v in read(E/'comparacion.json')['imagenes'].items())
 for key,entry in material.items():
  p=destino/key
  assert p.is_file()and p.stat().st_size==entry['bytes'] and p.parent==destino
 a=dict(m,estado='Interior M01 fotografiado en cliente y servidor privados',cambios=cambio,edicion_que_sustituye=PRIMERA['edicion'],probado_en_servidor=True,probado_en_cliente=True,
  interior=read(E/'interior.json'),dinteles=read(E/'dinteles.json'),capas=cambio['capas']['coinciden'],edicion=ed['sha'],archivo_edicion=ed['fichero'],edicion_bytes=ed['bytes'],edicion_anterior=ed['anterior'],edicion_contrastes=ed['contrastados'],
  modulo=ed['modulo'],sha_modulo=ed['sha_modulo'],carpeta=destino.as_posix(),material_entrega=material,
  ultima_visita=visits[-1],visitas=visits,imagenes=list(v['imagenes']),visor=(OUT/'index.html').as_posix(),galeria=dict(archivo='Baltic-Fotos.zip',firmas='SHA256SUMS.txt',indice=ficha(OUT/'fotos.json'),portada=ficha(OUT/'index.html'),revision=ficha(OUT/'definitivo/revision.json')),
  alcance='Revisión del interior y materiales de M01 sobre 16685721. Mismos emplazamiento, WRP y simulación. Paso en ambos sentidos en e03ffe52. Diez fotos de sala en 84a289d1. Seis fotos de cierre tras revestir los dinteles, con las mismas capas de paso, colisión, impacto y vista. No incorpora los otros tres lotes ni valida la IA.',
  registro=reg,reloj=rel,solares=hit['reservados_en_esta_rama'],conduccion_repetida=False,barca_repetida=False,medidos_fps_presentados=False,interaccion_puertas_probada=False,economia_integrada_en_esta_fase=False)
 nombre='Baltic-Moskovski.json'
 for root in (R,OUT,destino):save(root/nombre,a)
 assert sha(R/nombre)==sha(OUT/nombre)==sha(destino/nombre)
 print('Acta',sha(R/nombre),visits[-1]['run'],flush=True)
def cerrar():
 reporte=E/'galeria.json'
 if not reporte.exists():put(reporte,(T/'visor_sala_final/galeria.json').read_bytes())
 informe=read(reporte)
 assert informe['archivos']==61 and informe['pares']==23 and informe['enlaces']==2 and informe['navegacion']==[1366,390]
 assert informe['portada']==sha(OUT/'index.html')and informe['fotos']==sha(OUT/'fotos.json')
 a=read(OUT/'Baltic-Moskovski.json')
 archivos=read(OUT/'fotos.json')['archivos']
 for item in ('index.html','recorrido.svg','fotos.json','Baltic-Moskovski.json','definitivo/revision.json','definitivo/inspection.json'):
  archivos[item]=sha(OUT/item)
 for k,h in archivos.items():
  assert (OUT/k).resolve().is_relative_to(OUT.resolve()) and (OUT/k).as_posix().startswith(OUT.as_posix()+'/')
  assert sha(OUT/k)==h,k
 album=destino/a['galeria']['archivo']
 if not album.exists():
  with zipfile.ZipFile(album,'x',zipfile.ZIP_STORED) as ar:
   for k in sorted(archivos):ar.write(OUT/k,k)
 with zipfile.ZipFile(album) as ar:
  assert sorted(ar.namelist())==sorted(archivos)
  for k,h in archivos.items():assert code(ar.read(k))==h,k
 m=dict(a['material_entrega'])
 for p in (destino/'Baltic-Moskovski.json',destino/'LEEME.md',album):m[p.name]=ficha(p)
 assert not any(p.name not in m and p.name!='SHA256SUMS.txt' for p in destino.iterdir())
 lines=''.join(m[k]['sha256']+'  '+k+'\n' for k in sorted(m))
 put(destino/'SHA256SUMS.txt',lines.encode('ascii'))
 put(E/'SHA256SUMS.txt',lines.encode('ascii'))
 print('Galería',len(archivos),'entradas',m[album.name],len(m),'firmas',flush=True)
if __name__=='__main__':
 assert sys.argv[1:] in (['manifiesto'],['cerrar'])
 (manifiesto if sys.argv[1]=='manifiesto' else cerrar)()
