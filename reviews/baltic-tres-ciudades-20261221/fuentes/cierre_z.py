"""Releer las pruebas aportadas, el registro final y los archivos mostrados en la galería."""
from base_z import *
from banco_cobertura_z import contrato,AJUSTES,PRIMERO
def terminar(caja,nativo):
 r=T/caja;m=read(r/MAN);wr=m['terreno'];ed=read(r/'edicion.json');p=T/nativo
 fo=read(OUT/'Fotografias.json')
 assert m['mapa']==ed['mapa']==fo['mapa'] and m['mundo']==fo['mundo']==ed['mundo']==wr['wrp']
 assert wr['base']==WP and wr['red']==A['red'] and wr['alturas']==A['alturas']and wr['nodos']==0 and wr['altas']==523 and wr['movidos']==1038
 assert m['plantillas']==M['plantillas']and m['config']==M['config'] and m['malla']==M['malla']
 assert m['malla_sin_regenerar'] and not m['malla_corresponde_a_este_mundo']
 assert ed['modelos']==M['edicion_modelos'] and ed['contrastados']==M['edicion_contrastes']
 info=read(p/'accesos.json');ms=read(r/ADJ);old=read(p/'continuidad.json');red=read(p/'red-peatonal.json')
 assert info['mundo']==old['mundo']==red['mundo']==m['mundo']
 assert len(old['anteriores'])==171 and min(d['distancia']for d in old['anteriores'])>.9
 assert sha(r/ADJ)==m['indices'][ADJ] and len(ms)==1561
 assert len({q['id']for q in ms})==len(ms)and len({q['indice']for q in ms})==len(ms)
 for name in ['accesos','camaras','wrp','continuidad','solares','urbanizacion','red-peatonal']:
  outdata(E/(name+'.json'),(p/(name+'.json')).read_bytes())
 outdata(E/'registro.json',(r/ADJ).read_bytes());outdata(E/'capas.json',(r/'capas.json').read_bytes())
 casas={a['id']:a for a in ms if 'salidas'in a};det=info['resultado'];nucs={}
 comprobados={a['id']:a for v in det.values()for a in v['parcelas']}
 assert len(casas)==61 and casas.keys()==comprobados.keys()
 assert all({k:h[k]for k in ('path','ref','uso')}=={k:comprobados[j][k]for k in ('path','ref','uso')}for j,h in casas.items())
 n=0
 for k,l in det.items():
  g=red['nucleos'][k]
  assert not l['choque']and not any(g[j]for j in ('aislados','pasos_obstruidos','cruce_solar','sin_salida'))and g['control_negativo']
  assert l['portales']==g['portales']and len(l['solares']['acceso'])==g['accesos_reserva']==2
  assert min(v['margen']for v in l['accesos'])>.61 and min(v['piso'] for v in l['parcelas'])>0
  assert len([z for z in casas.values() if z['k']==k])==l['edificios']
  n+=l['portales']
  nucs[k]=dict(nombre=l['localidad'],previas=l['previas'],edificios=l['edificios'],usos=l['usos'],complementos=l['complementos'],portales=l['portales'],retirada_vegetacion=0,trasplantes=l['traslados'],solar=l['solares']['ref'],ejes=len(l['calles']),metros=round(sum(v['metros']for v in l['calles']),2),margen=round(min(z['margen']for z in l['accesos']),4),umbral_terreno=round(max(z['escalon']for z in l['parcelas']),4))
 assert n==122
 original=read(ANT/'contenido.json');mod=read(r/'contenido.json')
 cambios={k for k in mod if mod[k]!=original[k]}
 assert original.keys()==mod.keys()and cambios=={WORLD+'/'+v for v in [WRP,*read(r/'capas.json')['capas']]}
 assert mod[WORLD+'/'+WRP]==m['mundo']and mod[WORLD+'/'+q.NM]==m['malla']
 assert all(sha(OUT/k)==v for k,v in (fo['planos']|fo['kit']).items())
 assert len(fo['fotos'])==21 and len(fo['planos'])==6
 fotos=fo['fotos'];assert sha(OUT/'Galeria.html')==fo['galeria']
 assert all(sha(OUT/o['ruta'])==o['sha256']for o in fotos.values())
 assert fo['fotos_actuales']==len(AJUSTES)==16 and fo['anterior']==5 and fo['cobertura']==read(E/'cobertura.json')
 assert {k for k,o in fotos.items()if o['mapa']==m['mapa']}==set(AJUSTES)
 assert all(o['mapa']==PRIMERO and sha(OUT/o['ruta'])==o['sha256'] for o in fo['comparacion'].values())
 assert sha(r/'Baltic-Fotos.zip')==sha(OUT/'Baltic-Fotos.zip')
 for acta in fo['pruebas']:
  v=acta['visita'];x=read(E/v/'prueba.json')
  assert x['liberado']and x['cierre']['run_retired']and not x['propio_activo'] and x['estado']=='none'and x['prueba']['estado']=='SOLO_FOTOS'
  mk=contrato(v,m)
  assert x['mapa']==acta['mapa']==mk['mapa']and x['mundo']==acta['mundo']==mk['mundo']and x['addons']==mk['archivos']
  assert {k:o['sha256']for k,o in x['imagenes'].items()}==acta['imagenes']
  for k,o in fotos.items():
   if o['visita']==v:assert o['sha256']==acta['imagenes'][k]and o['mapa']==acta['mapa']
  assert x['servidor']['complete']and not x['servidor']['script_errors']and sha(E/v/'prueba.json')==acta['acta']
 salida=dict(mapa=m['mapa'],mundo=m['mundo'],anterior=MP,config=m['config'],edicion=ed['sha'],malla=m['malla'],malla_heredada=True,generada_con_mundo=m['malla_generada_con_mundo'],entradas=len(mod),entradas_conservadas=len(mod)-len(cambios),paquetes=len(m['pbo']),capas=m['hierba']['archivos'],objetos=wr['objetos'],modelos_base=wr['catalogo'],matrices_cambiadas=wr['movidos'],nodos=0,alturas=wr['alturas'],vias=wr['vias'],red=wr['red'],recursos_edicion=ed['recursos'],modelos_edicion=ed['modelos'],contrastados=ed['contrastados'],edificios=len(casas),portales=n,nucleos=nucs,reservas=len(read(p/'solares.json')),anteriores=len(old['anteriores']),paso_estudiado=red['ancho_peatonal'],prueba_cliente='fotografías en primera persona',prueba_de_puertas='geometría y muestra independiente en servidor',muestra=read(E/'muestra-puertas.json')['resumen'])
 save(E/'estado-01.json',salida)
 save(E/'estado-02.json',dict(mapa=m['mapa'],mundo=m['mundo'],galeria=sha(r/'Baltic-Fotos.zip'),vistas_nuevas=fo['fotos_actuales'],primera_visita=fo['anterior'],comparaciones=len(fo['comparacion']),hoja=fo['galeria'],fotos={k:dict(lugar=v['lugar'],titulo=v['pie'],resolucion=v['resolucion'],sha256=v['sha256'],mapa=v['mapa'])for k,v in fotos.items()}))
 print('Resumen',n,len(mod),len(cambios),len(fotos))
if __name__=='__main__':terminar(*sys.argv[1:])
