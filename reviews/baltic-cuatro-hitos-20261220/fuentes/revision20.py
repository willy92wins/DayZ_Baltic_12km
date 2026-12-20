"""Vincular al ZIP la lectura del terreno, las colisiones y las altas en el registro."""
from paquete20 import *
def medir(root,sector):
 m=read(root/MAN)
 w=m['terreno']
 assert w==read(sector/'wrp.json') and m['mundo']==w['wrp']
 assert w['base']==ANT['mundo'] and w['red']==ANT['terreno']['red'] and w['vias']==2792
 assert w['nodos']==414 and len(w['teselas'])==51 and w['catalogo']==17037 and w['clases']==7674
 assert w['objetos']==ANT['terreno']['objetos']+308 and m['altas']==w['altas']==308
 assert m['zip_releido'] and m['padre']==PARENT and m['malla_sin_regenerar'] and m['malla']==ANT['malla']
 assert set(m['archivos'])==set(PINS) and len(m['oficios'])==16
 archivo=root/m['fichero']
 if not archivo.exists():
  assert re.fullmatch('[a-f0-9]{64}',m['mapa']) and m['fichero']==NAME+'.zip'
  archivo=PUB/m['mapa'][:8]/m['fichero']
 assert archivo.is_file() and not archivo.is_symlink() and m['bytes']==archivo.stat().st_size
 h=read(root/'Baltic-Hitos.json')
 assert h['mapa']==m['mapa'] and h['mundo']==m['mundo']and h['oficios']==m['oficios']
 assert m['integrados']==h['integrados'] and m['integrados'][:6]==ANT['integrados']and len(m['integrados'])==12
 o=read(sector/'oficios.json');c=read(sector/'calzada.json');r=read(sector/'recorridos.json')
 assert o['mundo']==r['mundo']==c['mundo']==m['mundo'] and c['red']==w['red']
 assert c['originales_intactos']==73 and len(c['puentes'])==9 and len(c['vias'])==20 and len(c['distancias'])==62
 assert min(c['distancias'].values())>1.19 and c['negativo_m2']>50 and c['solape_m2']==0
 assert r['control']=='Entorno.S' and r['distancia']==0 and len(r['recorridos'])==21
 assert min(i['torso']for i in r['recorridos'])>.41 and max(i['cambio']for i in r['recorridos'])<.042
 of=o['grupos']
 assert len(of)==16 and sum(len(q['piezas'])for q in of.values())==21
 assert min(i['vegetacion']['colision']['distancia']for i in of.values())>.89
 for i,a in enumerate(m['oficios'],1):assert i==a['numero']and a['objetos']==of['%02d'%i]['piezas']
 altas=read(sector/'registro.json')
 reg=root/'registro_cuatro.json'
 assert read(reg)==altas+m['sustituciones']and sha(reg)==m['cuatro']['sha']==h['cuatro']['sha']
 assert len(altas)==308 and len({q['id']for q in read(reg)})==309
 assert len(m['sustituciones'])==1 and m['sustituciones'][0]['id']==19401527
 info=read(sector/'seleccion.json')
 assert info['paquetes']==sha(ORIG)and info['requisitos']==sha(EST)
 assert m['hierba']['capas']==sha(root/'capas.json')and m['hierba']['archivos']==84 and m['hierba']['solapes']==1800
 return m,h,r,c,o,reg,altas
def marca(root,sector):
 m,h,r,c,o,reg,altas=medir(root,sector)
 v=root.name.removeprefix('entrega')
 assert re.fullmatch('[1-9][0-9]',v)and sector.name=='terrenos'+v
 datos={k:m[k]for k in ('padre','mapa','mundo','malla','bytes','config')}
 ficha=dict(datos,registro_cuatro=sha(reg),altas=dict(collections.Counter(q['zona']for q in altas)),malla_actual=m['malla_corresponde_a_este_mundo'],revision='Seis emplazamientos, Mgá con cuadro ferroviario y dieciséis escenas de oficio. Comprobación geométrica sobre el terreno compilado.',capas=m['hierba']['capas'],recorridos=len(r['recorridos']),calzada=sha(sector/'calzada.json'),paquetes=m['archivos'],oficios=sha(sector/'oficios.json'),reemplazo=m['sustituciones'][0]['id'])
 assert ficha['malla_actual']is False and sum(ficha['altas'].values())==308
 grabar(EV/f'posiciones-{v}.json',reg.read_bytes())
 save(EV/f'estado-{v}.json',ficha)
 print(m['mapa'],m['mundo'],len(m['oficios']),len(m['archivos']),flush=True)
if __name__=='__main__':marca(Z/sys.argv[1],Z/sys.argv[2])
