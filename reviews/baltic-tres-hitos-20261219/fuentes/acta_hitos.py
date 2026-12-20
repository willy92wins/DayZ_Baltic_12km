"""Cierre de la versión con el registro activo y su evidencia de ejecución."""
from entregar_hitos import *
def cerrar():
 if not __debug__:raise RuntimeError('Usar Python sin -O')
 m=read(E/'compilacion.json');ed=read(E/'edicion.json')
 material=read(E/'material.json');g=read(E/'album.json');visits=read(E/'visitas.json')
 assert m['mapa']==ed['mapa']==PIN_FINAL and m['padre']==MAP and ed['sha']==PIN_ED
 assert m['mundo']==ed['mundo']==m['terreno']['wrp']
 assert material[m['fichero']]['sha256']==m['mapa'] and material[m['fichero']]['bytes']==m['bytes']
 assert material[ed['fichero']]['sha256']==ed['sha'] and material[ed['fichero']]['bytes']==ed['bytes']
 assert g['indice']['sha256']==sha(OUT/'index.html')
 assert visits==[sesion(n,m)for n in ('visita11','visita12')]
 w=read(E/'wrp.json')
 r=read(E/'registro.json')
 hit=read(DEST/'Baltic-Hitos.json')
 assert hit['mapa']==m['mapa']and hit['mundo']==m['mundo']
 assert hit['registro_m01']['matrix']==OLD['registro']['matrix']
 assert material['Baltic-Hitos.json']['sha256']==ed['hitos']==sha(DEST/'Baltic-Hitos.json')
 assert w['red']==OLD['terreno']['red'] and w['base']==OLD['mundo']
 assert g['zip']==ficha(DEST/g['archivo'])
 for k,d in material.items():
  p=DEST/k
  assert p.is_file()and p.stat().st_size==d['bytes']and p.resolve().parent==DEST.resolve()
 high={k:h for k,h in m['archivos'].items()if k not in OLD['archivos']}
 same={k:h for k,h in m['archivos'].items()if h==OLD['archivos'].get(k)}
 assert len(high)==3 and len(same)==2
 pre=m['pbo'][PBO];rep=pre['recursos'];su=read(E/'capas.json')
 assert len(rep)==18 and rep['config.bin']==m['config']and rep[WRP]==m['mundo']
 cambios=dict(anterior=MAP,entrega=m['mapa'],iguales=same,sin_cambio_en_principal=pre['conservados'],actualizados=rep,nuevos={},pbo_nuevos=high,eliminados=[],comunes={NM:m['malla']},capas=su)
 etapas=dict(OLD['entorno'],registro=read(E/'registro_plaza.json'),obra=hit['entorno_m01'])
 assert len(etapas['registro'])==len(OLD['entorno']['registro'])==23
 for old,new in zip(OLD['entorno']['registro'],etapas['registro']):
  for key in ('id','path','matrix','sha'):assert old[key]==new[key],key
 etapas['evidencia_previa']=MAP
 a=dict(m,estado='Casa de la Cultura, Capitanía y terminal maderera integradas. Visitas fotográficas de DayZ en el portátil.',probado_en_servidor=True,probado_en_cliente=True,mod=RUTA.partition('/')[0],cambios=cambios,
   exterior=OLD['exterior'],entorno=etapas,capas=su,capas_m01=OLD['capas'],reloj=OLD['reloj'],registro=hit['registro_m01'],registros=r,integrados=hit['integrados'],solares=hit['reservados_en_esta_rama'],
   edicion=ed['sha'],archivo_edicion=ed['fichero'],edicion_bytes=ed['bytes'],edicion_que_sustituye=ed['anterior'],edicion_anterior=ed['anterior'],edicion_contrastes=ed['contrastados'],
   carpeta=DEST.as_posix(),material_entrega=material,visitas=visits,ultima_visita=visits[-1],imagenes=[k for u in visits for k in u['tomas']],visor=(OUT/'index.html').as_posix(),galeria=g,
   alcance='Dos visitas de cámara con los seis PBO verificados. Comprobación geométrica de 17 itinerarios exteriores, 10 accesos y el giro de camiones. M01 conserva el resultado anterior. Sin recorrer en juego estos tres edificios de punta a punta. Malla de IA heredada.',
   advertencias=['Los dos edificios de Ust-Luga reciben un aviso por número de volúmenes de colisión durante la compilación del sector. Rendimiento pendiente de medir.', 'Avisos del entorno de pruebas consignados por sesión en carga.json.'],
   recorrido_continuo_ingame=False,conduccion_repetida=False,barca_repetida=False,medidos_fps_presentados=False,interaccion_puertas_probada=False,economia_integrada_en_esta_fase=False)
 assert len(a['imagenes'])==24 and not a['solares'] and a['malla_sin_regenerar']
 for folder in (DEST,OUT,R):save(folder/MANIFEST,a)
 assert sha(R/MANIFEST)==sha(OUT/MANIFEST)==sha(DEST/MANIFEST)
 put(DEST/'LEEME.md',(R/'LEEME.md').read_bytes())
 ctl=dict(material)
 for n in (MANIFEST,'LEEME.md',g['archivo']):ctl[n]=ficha(DEST/n)
 assert set(p.name for p in DEST.iterdir()if p.name!='SHA256SUMS.txt')==set(ctl)
 lines=''.join(ctl[k]['sha256']+'  '+k+'\n' for k in sorted(ctl))
 for folder in (DEST,E):put(folder/'SHA256SUMS.txt',lines.encode('ascii'))
 save(E/'entrega.json',ctl)
 print('Publicación privada',DEST,sha(R/MANIFEST),len(ctl),flush=True)
if __name__=='__main__':cerrar()
