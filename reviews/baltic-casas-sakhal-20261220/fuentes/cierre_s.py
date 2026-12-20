"""Resumen comprobable, sin recopilar identificadores de usuario ni del equipo."""
from casas_s import *
def terminar(caja,nativo):
 r=T/caja;m=read(r/MAN);wr=m['terreno'];ed=read(r/'edicion.json');p=T/nativo
 fo=read(OUT/'Fotografias.json');f=E/fo['recorrido']
 rec=read(f/'traza.json');prueba=read(f/'prueba.json')
 assert sha(f/'traza.json')==prueba['prueba']['traza']and prueba['prueba']['estado']=='ACCESOS_Y_FOTOS'
 assert m['mapa']==ed['mapa']==fo['mapa']==prueba['mapa'] and m['mundo']==fo['mundo']==ed['mundo']==wr['wrp']
 assert wr['base']==WP and wr['red']==A['red'] and wr['alturas']==A['alturas']and wr['nodos']==wr['altas']==wr['movidos']==0
 assert m['plantillas']==read(E/'dependencia.json')['plantillas']and m['config']==read(E/'dependencia.json')['config']
 assert sha(E/'accesos.json')==sha(p/'accesos.json') and sha(E/'registro.json')==m['indices'][ADJ]
 assert ed['modelos']==M['edicion_modelos'] and ed['contrastados']==M['edicion_contrastes']
 info=read(E/'accesos.json');ms=read(E/'registro.json')
 filas=[]
 for a,o,b in zip(info['casas'],ms,rec['por_casa'],strict=True):
  assert a['id']==b['id']==o['id'] and a['orden']==b['servidor']['orden']==b['cliente']['orden']
  assert a['clase'].lower()==b['modelo'].lower()==o['clase'].lower()
  assert len(a['puertas'])==len(b['puertas'])and o['antes']==o['matrix']
  assert b['salud'][0]==b['salud'][1]
  def medir(t):
   return dict(muestras=t['muestras'],metros=round(t['metros'],3),segundos=round(t['segundos'],3),puertas=t['orden'],mayor_paso_entre_muestras_m=round(t['separacion_mayor'],3))
  filas.append(dict(id=a['id'],localidad=a['lugar'],clase=a['clase'],base=o['base'],posicion=o['matrix'][9:],puertas=len(a['puertas']),cruces=len(a['orden']),elementos_interiores=a['muebles'],holgura_eje_previsto_m=round(a['menor_holgura'],4),cambio_cota_pisable_m=round(a['cambio_piso'],5),giro_a_mueble_m=round(min(z['mobiliario']for z in a['puertas']),4),salud_sin_variacion=True,servidor=medir(b['servidor']),cliente=medir(b['cliente'])))
 n=sum(x['conservados']for x in m['pbo'].values())
 assert n+2==len(read(r/'contenido.json'))==20535
 salida=dict(mapa=m['mapa'],mundo=m['mundo'],anterior=MP,config=m['config'],edicion=ed['sha'],malla=m['malla'],malla_heredada=True,generada_con_mundo=m['malla_generada_con_mundo'],entradas=n+2,entradas_conservadas=n,paquetes=len(m['pbo']),cambiados=[WORLD+'/config.bin',WORLD+'/'+WRP],objetos=wr['objetos'],modelos_base=wr['catalogo'],objetos_sector=wr['contrastados'],matrices_cambiadas=wr['movidos'],nodos=0,alturas=wr['alturas'],vias=wr['vias'],red=wr['red'],casas=filas,puertas=sum(a['puertas']for a in filas),cruces=sum(a['cruces']for a in filas),hitos=rec['hitos'],cambio_localidad_excluido=rec['cambios_de_localidad']==1,servidor_acciona_puertas=True,cliente_marcha=True,metros=round(fo['metros'],3),recursos_edicion=ed['recursos'],modelos_edicion=ed['modelos'],contrastados=ed['contrastados'])
 assert salida['puertas']==6 and salida['cruces']==9 and salida['hitos']==23 and prueba['liberado']
 save(E/'estado-01.json',salida)
 fotos=fo['fotos'];assert sha(OUT/'Galeria.html')==fo['galeria']
 assert all(sha(OUT/o['ruta'])==o['sha256']for o in fotos.values())
 assert sha(r/'Baltic-Fotos.zip')==sha(OUT/'Baltic-Fotos.zip')
 save(E/'estado-02.json',dict(mapa=m['mapa'],mundo=m['mundo'],galeria=sha(r/'Baltic-Fotos.zip'),vistas_nuevas=len(fotos),hoja=fo['galeria'],fotos={k:dict(lugar=v['lugar'],titulo=v['pie'],resolucion=v['resolucion'],sha256=v['sha256'])for k,v in fotos.items()}))
 print('Resumen',salida['metros'],salida['cruces'],len(fotos))
if __name__=='__main__':terminar(*sys.argv[1:])
