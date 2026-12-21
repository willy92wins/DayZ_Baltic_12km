"""Control independiente de la edición, las reservas y el ZIP. No atribuye acciones del jugador al cálculo geométrico."""
from base_n import *
def privar(caja,nativo,web='publico'):
 r=T/caja;m=read(r/MAN);wr=m['terreno'];ed=read(r/'edicion.json');p=T/nativo
 destino=OUT if web=='publico'else T/web
 assert m['mapa']==ed['mapa'] and m['mundo']==ed['mundo']==wr['wrp']
 pl=m['nucleos'].get('placa');corr=3*int(bool(pl))
 exp=read(p/'seleccion.json')
 if pl:
  ri=read(p/'rio.json')
  assert ri['mundo']==wr['wrp']and ri['alturas']==wr['alturas']==m['nucleos']['ribera']['alturas']
  assert pl==exp['placa'] and pl['pbo']==ri['pieza']['pbo']==m['archivos'][pl['archivo']]
  assert len(m['nucleos']['ribera']['nodos'])==wr['nodos']==108
  assert ri['pieza']['diferencias']==[0.,0.]and len(set(ri['pieza']['raices']))==exp['ribera']['afectados']
  assert ri['pieza']['lecho']==pl['lecho']and pl['lecho']['triangulos']==1407
  assert set(ri['quiebros'])=={'pico','vivero','codo'} and all(x['desfase']<.0005 for x in ri['quiebros'].values())
  assert set(ri['control'])=={'recodo','huerta'}
  hu=ri['pieza']['huerta']
  assert all(pl['huerta'][k]==v for k,v in hu.items()) and hu['cambio_visible']==0 and hu['apoyos']==563 and hu['contactos']==1365
  g0=ri['control']['huerta']['conjunto_grava']
  assert g0['desfase_anterior']>.06 and g0['desfase_actual']<.00001
  assert g0['cambio_estado_anterior_m2']>3.2 and g0['desajustes_despues']==0
  for caso,v in ri['control'].items():
   assert not v['antes']['0.01']['conexion']
   for s in ('vista','contacto'):
    assert all(v[s][q0]['conexion']for q0 in ('0.01','0.08','0.18'))and not v[s]['islas']
 else:assert wr['alturas']==A['alturas']and wr['nodos']==0
 assert wr['base']==WP and wr['red']==A['red'] and wr['alturas']==exp['terreno']and wr['nodos']==len(exp['nodos']) and wr['altas']==m['altas']
 assert wr['objetos']==A['objetos']+m['altas'] and wr['vias']==A['vias']
 assert m['plantillas']==M['plantillas']and m['config']==M['config'] and m['malla']==M['malla']
 assert m['malla_sin_regenerar'] and not m['malla_corresponde_a_este_mundo']
 assert ed['modelos']==M['edicion_modelos']+corr and ed['contrastados']==M['edicion_contrastes']+corr
 info=read(p/'accesos.json');ms=read(r/ADJ);old=read(p/'continuidad.json');red=read(p/'red-peatonal.json')
 pasos=read(p/'pasos-exteriores.json');urb=read(p/'urbanizacion.json');agua=read(p/'agua-y-pasos.json')
 assert info['mundo']==old['mundo']==red['mundo']==m['mundo']==pasos['mundo']==agua['mundo']
 assert len(old['anteriores'])==299 and min(d['distancia']for d in old['anteriores'])>.9
 assert old['recuento']['reserva']==6 and old['recuento']['ciudad']==122
 assert sha(r/ADJ)==m['indices'][ADJ] and len(ms)==wr['altas']+wr['movidos']
 assert len({q['id']for q in ms})==len(ms)and len({q['indice']for q in ms})==len(ms)
 assert len(pasos['pasos'])==2 and all(x['distancia_min']>x['ancho']/2 for x in pasos['pasos'])
 ingresos={x['id']:x for x in ms if 'antes'not in x}
 ajuste={x['id']:x for x in ms if 'antes'in x}
 assert len(ingresos)==wr['altas']and len(ajuste)==wr['movidos']
 assert all(x['antes'][:9]==x['matrix'][:9] for x in ajuste.values())
 casas={a['id']:a for a in ms if 'salidas'in a};det=info['resultado'];nucs={}
 comprobados={a['id']:a for v in det.values()for a in v['parcelas']}
 assert len(casas)==271 and casas.keys()==comprobados.keys()
 assert all({k:h[k]for k in ('path','ref','uso')}=={k:comprobados[j][k]for k in ('path','ref','uso')}for j,h in casas.items())
 n=0
 assert set(det)==set(BLOQUE)==set(red['nucleos'])==set(urb)
 for k,l in det.items():
  g=red['nucleos'][k]
  assert not l['choque']and not any(g[j]for j in ('aislados','pasos_obstruidos','cruce_solar','sin_salida'))and g['control_negativo']
  assert l['portales']==g['portales']
  assert (g['via']=='lancha')==(k=='P01')
  if l['solares']:
   assert len(l['solares']['acceso'])==g['accesos_reserva']==2
  if l['portales']:
   assert all(v['margen']>.61 and (v['tronco']==None or v['tronco']>.60) for v in l['accesos'])
   assert agua['muestras'][k]['pasos']==l['portales']and not agua['muestras'][k]['en_agua']
  for v in l['parcelas']:
   medible=casas[v['id']].get('suelo_util',True)
   assert v['piso']>.001 if medible else v['piso']is None
  assert len([z for z in casas.values() if z['k']==k])==l['edificios']
  n+=l['portales']
  nucs[k]=dict(nombre=l['localidad'],previas=l['previas'],edificios=l['edificios'],usos=l['usos'],complementos=l['complementos'],portales=l['portales'],vegetacion=l['altas']-l['edificios']-l['complementos'],traslados=l['traslados'],ejes=len(urb[k]['calles']),plazas=len(urb[k]['plazas']))
 assert n==535
 original=read(ANT/'contenido.json');mod=read(r/'contenido.json')
 cambios={k for k in mod if mod[k]!=original[k]}
 assert original.keys()==mod.keys()and cambios=={WORLD+'/'+v for v in [WRP,*read(r/'capas.json')['capas']]}|({pl['modelo'],pl['huerta']['modelo'],pl['margen']['modelo']}if pl else set())
 assert mod[WORLD+'/'+WRP]==m['mundo']and mod[WORLD+'/'+q.NM]==m['malla']
 kits=read(OUT/'Encargos.json');fichas=read(destino/'Censo.json')
 assert m['mapa']==fichas['mapa']and m['mundo']==fichas['mundo']
 assert sha(destino/'Mapa.html')==fichas['plano'] and sha(destino/'Censo.csv')==fichas['tabla']
 if pl:assert sha(destino/'Orilla.html')==fichas['orilla']and m['mundo'][:8].encode()in (destino/'Orilla.html').read_bytes()
 assert all(sha(OUT/k)==v0 for k,v0 in kits['kit'].items())
 assert fichas['encaje']==sha(destino/'Encaje.html')and fichas['perfiles']==sha(destino/'Perfiles.json')
 datos_perfiles=read(destino/'Perfiles.json')
 uniones=read(destino/'Umbrales.json')
 assert fichas['umbrales']==sha(destino/'Umbrales-Baltic.zip')and set(uniones['guias'])==set(datos_perfiles['solares'])
 barrios=read(destino/'Entornos.json')
 assert fichas['entornos']==sha(destino/'Entornos.html')and barrios['mundo']==m['mundo']and barrios['base']==wr['alturas']
 assert set(barrios['zonas'])==set(uniones['guias'])
 for ref,u in barrios['zonas'].items():
  z=datos_perfiles['solares'][ref]
  assert u['medidas']==[z['ancho'],z['fondo'],z['alto']]and len(u['puerta'])==2 and u['vecinos']
  assert all(q['luz']==f['luz']for q,f in zip(u['puerta'],uniones['guias'][ref]['pasos'],strict=True))
 assert uniones['mundo']==m['mundo']and uniones['alturas']==wr['alturas']
 for ref,u in uniones['guias'].items():
  f=datos_perfiles['solares'][ref]
  assert sha(destino/u['ruta'])==u['guia']and u['solar']==f['guia']and len(u['pasos'])==len(f['pasos'])==2
  for x,y in zip(u['pasos'],f['pasos'],strict=True):
   assert x['origen']==y['centro']and x['luz']==y['ancho']and x['union']<.000003 and x['holgura']>-.000003
   assert abs(x['desnivel']+y['centro'][1])<.00001
 assert uniones['tabla']['lineas']==65 and uniones['tabla']['union']<1.e-6 and uniones['tabla']['pendiente']<.034
 assert datos_perfiles['mundo']==m['mundo']and datos_perfiles['alturas']==wr['alturas']and len(datos_perfiles['solares'])==14
 assert {d0['enc']:d0['id']for d0 in fichas['lugares']if d0['enc']}=={k:d0['zona']for k,d0 in datos_perfiles['solares'].items()}
 assert len(fichas['lugares'])==74 and sum(1 for x in fichas['lugares']if 'plano'in x)==61
 assert set(x['enc']for x in fichas['lugares']if x['enc'])==set(kits['nuevos']+kits['anteriores'])
 assert sum(1 for x in fichas['lugares']if x['id'].startswith('L'))==47
 pre=[k for k,v0 in nucs.items()if k in K and v0['edificios']>0]
 assert set(pre)==set(MAYORES+VILLAS)
 dato=lambda z:sum(v[z]for v in nucs.values())
 assert dato('previas')==103 and dato('traslados')==wr['movidos']
 assert dato('vegetacion')+dato('complementos')+len(casas)==len(ingresos)
 assert dato('ejes')==99 and dato('plazas')==23
 pisos=[v['piso']for v in comprobados.values()if v['piso']!=None]
 assert len(pisos)==264
 salida=dict(mapa=m['mapa'],mundo=m['mundo'],anterior=MP,config=m['config'],edicion=ed['sha'],malla=m['malla'],malla_heredada=True,generada_con_mundo=m['malla_generada_con_mundo'],entradas=len(mod),entradas_conservadas=len(mod)-len(cambios),entradas_modificadas=len(cambios),pbo=len(m['archivos']),objetos=wr['objetos'],modelos=wr['catalogo'],clases=wr['clases'],viales=wr['vias'],altura=wr['alturas'],red=wr['red'],altas=len(ingresos),movidos=len(ajuste),vegetacion=dato('vegetacion'),edificios=len(casas),detalle=dato('complementos'),portales=n,portales_centros=sum(nucs[k]['portales']for k in pre),edificios_centros=sum(nucs[k]['edificios']for k in pre),sin_suelo_horizontal=[v['ref']for v in comprobados.values()if v['piso']==None],pisos=len(pisos),min_piso=min(pisos),anterior_menor=min(d['distancia']for d in old['anteriores']),paso_menor=min(v['margen']for l in det.values()for v in l['accesos']),tronco_menor=min(v['tronco']for l in det.values()for v in l['accesos']if v['tronco']!=None),ejes=dato('ejes'),plazas=dato('plazas'),ejes_m=sum(g['metros']for d in det.values()for g in d['calles']),muestras_agua=sum(a['muestras']for a in agua['muestras'].values()),anteriores=len(old['anteriores']),reservas=len(m['nucleos']['reservas']),exteriores=len(pasos['pasos']),encargos=len(kits['nuevos']),en_curso=len(kits['anteriores']),nucleos=nucs)
 assert salida['edificios_centros']==243 and salida['portales_centros']==481
 if pl:
  j=ri['pieza']['margen']
  assert all(pl['margen'][k]==v for k,v in j.items())and pl['orillas']==ri['pieza']['orillas']
  cortes=j['piezas']['encuentro']['cosido']
  assert cortes['ahora']==0 and cortes['antes']>=18 and cortes['max_ahora']<.005
  cubiertas=[*pl['orillas'].values(),*j['piezas'].values()]
  salida.update(encuentros=cortes,triangulos_orillas=sum(v['triangulos']for v in cubiertas),
    bordes_enterrados=min(v['margen']for v in cubiertas))
  assert salida['bordes_enterrados']>.06
  for pieza in (pl,pl['huerta'],pl['margen']):
   assert mod[pieza['modelo']]==pieza['compiled']and original[pieza['modelo']]==pieza['anterior']
  salida.update(grava_huerta=g0,apoyos_huerta=hu['apoyos'],pisada_huerta=hu['contactos'])
  s=m['nucleos']['ribera']
  salida.update(nodos=wr['nodos'],arboles_ribera=len(ri['pieza']['raices']),recolocados=s['recolocados'],max_traslado=s['max_distancia'],linderos={k:sum(len(ids)for ids in v.values())for k,v in m['nucleos']['linderos'].items()},rio=sha(p/'rio.json'),pbo_agua=pl['pbo'])
  ext=read(p/'exterior.json');od=read(p/'orden.json')
  assert ext['mundo']==od['mundo']==wr['wrp']and len(ext['nodos'])==15
  assert len(ext['censo']['raices'])+ext['censo']['iguales']==wr['objetos']
  assert ext['censo']['carreteras']==wr['red']
  assert ext['ladera']['previo']['desvio']>1.2 and abs(ext['ladera']['actual']['desvio'])<.01
  assert set(ext['zonas'])=={'bosque','paso'}
  for v in ext['zonas'].values():
   assert v['actual']['0.01']['giros'][0][0]<31 and v['actual']['0.18']['ancho_minimo']>7
  salida.update(exterior=sha(p/'exterior.json'),orden=sha(p/'orden.json'))
  assert sum(salida['linderos'].values())==175 and salida['vegetacion']==329 and salida['detalle']==1676
 assert fichas['taller']==sha(destino/'Taller.html')==sha(OUT/'Taller.html')
 salida.update(entornos=fichas['entornos'],taller=fichas['taller'],umbrales=fichas['umbrales'],guias=len(uniones['guias']),rodadas=uniones['tabla']['lineas'])
 return salida
def resumen(caja,nativo,web):
 salida=privar(caja,nativo,web)
 if web=='publico':
  p=T/nativo;r=T/caja
  for name in ['accesos','camaras','wrp','continuidad','solares','urbanizacion','red-peatonal','equipos','pasos-exteriores','agua-y-pasos']+(['rio','orden','exterior'] if 'rio'in salida else []):
   outdata(E/(name+'.json'),(p/(name+'.json')).read_bytes())
  outdata(E/'registro.json',(r/ADJ).read_bytes());outdata(E/'capas.json',(r/'capas.json').read_bytes())
  save(E/'estado-01.json',salida)
 else:save(T/web/'estado-01.json',salida)
 print({k:v for k,v in salida.items()if isinstance(v,(float,int))})
if __name__=='__main__':resumen(*sys.argv[1:])
