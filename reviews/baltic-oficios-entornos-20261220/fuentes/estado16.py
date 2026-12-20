"""Inventario verificable de los cambios en el WRP y las rutas. Sin datos del banco de pruebas."""
from paquete16 import *
def copias(caja,nativo):
 r=T/caja;sect=T/nativo
 m=read(r/MAN);esc=read(sect/'seleccion.json')
 w=m['terreno'];a=read(sect/'accesos.json');h=read(r/'capas.json');rr=read(r/ADJ);cam=read(sect/'camaras.json')
 assert w['base']==WP and w['wrp']==m['mundo']==a['mundo']==cam['mundo']==sha(sect/'final'/WRP)
 assert m['malla']==M['malla']==read(r/'contenido.json')[WORLD+'/'+q.NM] and m['malla_sin_regenerar']
 assert all(w[k]==A[k]for k in ('red','alturas','vias')) and w['nodos']==0 and w['movidos']==1
 assert len(rutas:=[v for p in a['puntos']for v in p['pasos']])==a['huellas']==27
 assert {n for n in m['archivos'] if m['archivos'][n]!=M['archivos'][n]}=={PBO}
 assert set(m['archivos'])==set(M['archivos'])and len(m['archivos'])==27
 comprobar={n:sha(r/n)for n in m['indices']};assert comprobar==m['indices']
 assert sum(u['uso']=='entorno'for u in rr)==16 and sum(u['uso']=='ribera'for u in rr)==81
 assert all(k['exterior']==0 for k in h['capas'].values())and h['union']==1380
 ejes=round(sum(v['largo_m']for v in rutas),2)
 libre=min(min(v['radio_m'],v['vegetacion_m'])for v in rutas)
 assert libre>=.375 and ejes==299.90 and len(cam['datos'])==19
 plantas=sum(u['uso']=='ribera' for u in rr);fig=w['catalogo']-A['catalogo']
 assert plantas+fig==len(rr) and len({u['id']for u in rr})==len(rr)==w['altas'] and w['objetos']==A['objetos']+len(rr)
 assert m['oficios'][5]['centro']==esc['cartelera']['origen'] and [u['id']for u in m['ajustes']]==[19402925]
 assert len(esc['lugares'])==16
 secciones=[]
 for i,(lugar,op,c)in enumerate(zip(esc['lugares'],m['oficios'],a['puntos'],strict=True),1):
  assert lugar['numero']==op['numero']==i==c['indice']
  assert lugar['localidad']==op['localidad']==c['seccion']
  reg=[u for u in rr if u['id']in [lugar['id'],*lugar['plantas']]]
  assert len(reg)==1+len(lugar['plantas'])
  assert len(lugar['tris'])==4 and all(s>t for s,t in zip(lugar['tris'],lugar['tris'][1:]))
  secciones.append(dict(numero=i,localidad=lugar['localidad'],oficio=op['nombre'],centro=op['centro'],centro_entorno=lugar['punto'],grupos=lugar['grupos'],plantas=len(reg)-1,modelos=reg,pasos=c['pasos'],triangulos=lugar['tris'],bytes=lugar['bytes']))
 totalidad=sum(u['bytes']for u in secciones)
 info=dict(mapa=m['mapa'],mundo=m['mundo'],anterior=MP,anterior_wrp=WP,malla=m['malla'],malla_sin_regenerar=True,objetos=w['objetos'],altas=w['altas'],plantas=plantas,figuras=fig,bytes_modelos=totalidad,ajustes=m['ajustes'],capas=len(h['capas']),solapes=h['union'],pixeles_con_solapes=sum(k['pixeles']for k in h['capas'].values()),exteriores_modificados=0,alturas=w['alturas'],red=w['red'],vias=w['vias'],controles_costa=w['banderas']['costa'],pasos=len(rutas),longitud_m=ejes,radio_minimo_m=libre,alcance=a['alcance'],camaras=len(cam['datos']),pbo_conservados=26,pbo_modificado=PBO,entradas=sum(v['conservados']+v['modificados']+len(v['agregados'])for v in m['pbo'].values()),entradas_conservadas=sum(v['conservados']for v in m['pbo'].values()))
 save(E/'estado-01.json',info);save(E/'posiciones-01.json',dict(mundo=m['mundo'],sitios=secciones))
 for k in ['wrp','accesos','camaras','seleccion']:outdata(E/(k+'.json'),(sect/(k+'.json')).read_bytes())
 print(m['mapa'],ejes,libre,totalidad,info['entradas'],info['entradas_conservadas'])
if __name__=='__main__':copias(*sys.argv[1:])
