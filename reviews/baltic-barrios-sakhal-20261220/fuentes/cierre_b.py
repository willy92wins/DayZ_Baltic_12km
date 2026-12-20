"""Resumen comprobable, sin recopilar identificadores de usuario ni del equipo."""
from base_b import *
def terminar(caja,nativo):
 r=T/caja;m=read(r/MAN);wr=m['terreno'];ed=read(r/'edicion.json');p=T/nativo
 fo=read(OUT/'Fotografias.json');f=E/fo['recorrido']
 rec=read(f/'traza.json');prueba=read(f/'prueba.json')
 assert sha(f/'traza.json')==prueba['prueba']['traza']and prueba['prueba']['estado']=='ACCESOS_Y_FOTOS'
 assert m['mapa']==ed['mapa']==fo['mapa']==prueba['mapa'] and m['mundo']==fo['mundo']==ed['mundo']==wr['wrp']
 assert wr['base']==WP and wr['red']==A['red'] and wr['alturas']==A['alturas']and wr['nodos']==0 and wr['altas']==436 and wr['movidos']==547
 assert m['plantillas']==M['plantillas']and m['config']==M['config'] and m['malla']==M['malla']
 assert m['malla_sin_regenerar'] and not m['malla_corresponde_a_este_mundo']
 assert ed['modelos']==M['edicion_modelos'] and ed['contrastados']==M['edicion_contrastes']
 info=read(p/'accesos.json');ms=read(r/ADJ);old=read(E/'continuidad.json')
 assert info['mundo']==old['mundo']==m['mundo']and info['control_negativo']
 assert len(old['anteriores'])==56 and min(d['distancia']for d in old['anteriores'])>.9
 assert sha(r/ADJ)==m['indices'][ADJ]
 for name,src in [('accesos.json',p/'accesos.json'),('registro.json',r/ADJ),('camaras.json',p/'camaras.json'),('wrp.json',p/'wrp.json'),('capas.json',r/'capas.json')]:
  outdata(E/name,src.read_bytes());assert sha(E/name)==sha(src)
 assert len(info['casas'])==115 and len(ms)==983
 casas={a['id']:a for a in info['casas']};colocadas={o['id']:o for o in ms if 'tipo'in o}
 assert len(casas)==115 and casas.keys()==colocadas.keys()
 assert all({k:h[k]for k in ('tipo','clase','ref','localidad')}=={k:colocadas[j][k]for k in ('tipo','clase','ref','localidad')}for j,h in casas.items())
 dim=list(casas.values());prts=[q for d in dim for q in d['puertas']]
 minimos={k:round(min(r[k]for r in dim),4)for k in ('margen','externos','arbol','copa','apoyo_min','suelo_min','fachada')}
 maximos={k:round(max(r[k]for r in dim),4)for k in ('pendiente','peldaño','salto_vial')}
 marcos=[u for pt in prts for u in pt.get('tabique',())]
 assert max(g['invasion_m']for g in marcos)<.025 and min(g['paso_m']for g in marcos)>.50
 filas=[]
 for b in rec['por_casa']:
  a=casas[b['id']];o=colocadas[b['id']]
  assert a['orden']==b['servidor']['orden']==b['cliente']['orden']
  assert a['clase'].lower()==b['modelo'].lower()==o['clase'].lower()
  assert len(a['puertas'])==len(b['puertas'])==4 and b['salud'][0]==b['salud'][1]
  def medir(t):
   return dict(muestras=t['muestras'],metros=round(t['metros'],3),segundos=round(t['segundos'],3),puertas=t['orden'],mayor_paso_entre_muestras_m=round(t['separacion_mayor'],3))
  filas.append(dict(ref=a['ref'],localidad=a['localidad'],clase=a['clase'],posicion=o['matrix'][9:],puertas=len(a['puertas']),cruces=len(a['orden']),elementos_interiores=a['muebles'],holgura_eje_previsto_m=round(a['margen'],4),cambio_cota_pisable_m=round(a['peldaño'],5),salud_sin_variacion=True,servidor=medir(b['servidor']),cliente=medir(b['cliente'])))
 n=sum(x['conservados']for x in m['pbo'].values())
 total=n+1+m['hierba']['archivos']
 assert total==len(read(r/'contenido.json'))==20535 and len(m['pbo'])==27
 plano=collections.Counter(o['tipo']for o in dim)
 for k in m['barrios']['programa']:
  vk=[v for v in dim if v['k']==k]
  assert {v['tipo']for v in vk}==set(m['barrios']['programa'][k]['tipos'])
  assert sorted({v['tipo'][0]for v in vk})==(['s']if k=='L0103'else['c','s'])
 assert len(m['barrios']['programa'])==44 and len(plano)==13
 assert {o['ref']for o in filas}=={'L0092-B','L2124-A'}
 salida=dict(mapa=m['mapa'],mundo=m['mundo'],anterior=MP,config=m['config'],edicion=ed['sha'],malla=m['malla'],malla_heredada=True,generada_con_mundo=m['malla_generada_con_mundo'],entradas=total,entradas_conservadas=n,paquetes=len(m['pbo']),capas=m['hierba']['archivos'],objetos=wr['objetos'],modelos_base=wr['catalogo'],matrices_cambiadas=wr['movidos'],nodos=0,alturas=wr['alturas'],vias=wr['vias'],red=wr['red'],casas=filas,puertas=sum(a['puertas']for a in filas),cruces=sum(a['cruces']for a in filas),hitos=rec['hitos'],cambio_localidad_excluido=rec['cambios_de_localidad']==1,servidor_acciona_puertas=True,cliente_marcha=True,metros=round(fo['metros'],3),recursos_edicion=ed['recursos'],modelos_edicion=ed['modelos'],contrastados=ed['contrastados'],puertas_geometria=len(prts),tipos=plano,localidades=44,casas_sakhal=sum(v for k,v in plano.items()if k[0]=='s'),casas_chernarus=sum(v for k,v in plano.items()if k[0]=='c'),minimos_m=minimos,maximos=maximos,referencias_interiores=sum(d['muebles']for d in dim),contacto_en_marco_min_al_eje_m=round(min(z['paso_m']for z in marcos),4),anteriores=old['recuento'],min_a_anteriores_m=min(d['distancia']for d in old['anteriores']))
 assert salida['puertas']==8 and salida['cruces']==8 and salida['puertas_geometria']==351 and salida['hitos']==23 and prueba['liberado']
 assert salida['casas_sakhal']==47 and salida['casas_chernarus']==68 and salida['referencias_interiores']==2053
 assert len(fo['fotos'])==47 and len(fo['planos'])==60 and len(fo['viviendas'])==115
 assert all(sha(OUT/k)==v for k,v in fo['planos'].items())
 save(E/'estado-01.json',salida)
 fotos=fo['fotos'];assert sha(OUT/'Galeria.html')==fo['galeria']
 assert all(sha(OUT/o['ruta'])==o['sha256']for o in fotos.values())
 assert sha(r/'Baltic-Fotos.zip')==sha(OUT/'Baltic-Fotos.zip')
 save(E/'estado-02.json',dict(mapa=m['mapa'],mundo=m['mundo'],galeria=sha(r/'Baltic-Fotos.zip'),vistas_nuevas=len(fotos),hoja=fo['galeria'],fotos={k:dict(lugar=v['lugar'],titulo=v['pie'],resolucion=v['resolucion'],sha256=v['sha256'])for k,v in fotos.items()}))
 print('Resumen',salida['metros'],salida['cruces'],len(fotos))
if __name__=='__main__':terminar(*sys.argv[1:])
