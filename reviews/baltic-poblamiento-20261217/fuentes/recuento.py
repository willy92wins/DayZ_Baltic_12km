"""Cifras públicas del poblamiento y distancias medidas en la revisión instalada."""
from detalles import *
def reunir(root):
 meta=read(root/'Baltic-Poblacion.json')
 ref=read(E/'referencia.json')
 reg=read(root/'registro.json')
 hit=read(root/'hitos.json')
 pieza={q.ref:q for q in traer()}
 h,g=firme()
 assert code(h.tobytes())==meta['terreno']['alturas']
 lotes=[q.ref for q in pieza.values()if q.futuro]
 assert set(lotes)=={'M01','B01','U01','P01'} and not set(lotes)&set(reg)
 inc=read(D0/'transito.json');pre=read(D0/'nuevo_paso.json')
 assert inc['paso']==.27 and pre['paso']==.32 and not inc['incidencias']and not pre['incidencias']
 assert [(i['id'],i['puerta'])for i in inc['exteriores']]==[(i['id'],i['puerta'])for i in pre['exteriores']]
 assert len(inc['exteriores'])==172
 reales=[i for i in inc['exteriores']if i['tipo']!='reserva']
 assert len(reales)==168 and set(i['id']for i in reales)<=set(reg)
 assert all(r['tipo']==reg[r['id']]['uso']for r in reales)
 porzona={};vecindad={}
 for k in 'MBUP':
  usos=Counter(p['uso']for p in reg.values()if p['loc']==k)
  portales=[i for i in reales if reg[i['id']]['loc']==k]
  porzona[k]=dict(usos=usos,objetos=sum(usos.values()),salidas_a_calle=len(portales),
   longitud_mayor=max(i['largo']for i in portales),punto_exterior_max_desde_inicio=max(i['inicio']for i in portales))
  if k!='P':
   casas=[q for q in pieza.values()if q.loc==k and q.uso=='vivienda'and(k!='M'or q.k.startswith('houseblock_'))]
   p=matriz([matriz(reg[q.ref]['matrix'])[9::2]for q in casas])
   dist=cKDTree(p).query(p,k=2)[0][:,1]
   comparable=ref['intervalos']['urbano'if k=='M'else 'rural']
   vecindad[k]=dict(n=len(p),p10_a_p90=np.percentile(dist,[10,25,50,75,90]).round(2).tolist(),referencia=comparable['vecino'],muestra=comparable['n'])
 assert sum(q['objetos']for q in porzona.values())==meta['terreno']['altas']
 assert [porzona[k]['usos']['vivienda']for k in 'MBUP']==[17,11,9,0]
 antes=read(ORIG/'implantar.json')
 assert all(p['id']==reg[p['ref']]['id']for p in antes if p['uso']!='rodadura')
 revisiones=Counter(p['uso']for p in antes if np.max(abs(matriz(p['matrix'])-reg[p['ref']]['matrix']))>.00001)
 ids=Counter(p['uso']for p in antes if p['id']!=reg[p['ref']]['id'])
 assert ids=={'rodadura':46}
 ramas={k:{s:len(t)for s,t in read(D0/('ramas'+k+'.json')).items()}for k in 'AB'}
 assert sum(ramas['B'].values())==0
 sueltos={k:len(u)for k,u in read(D0/'replanteo_final.json').items()}
 q=pieza['Bs2'];granero=[]
 for lado in (-1,1):
  a=rect(q.rel(-.1,lado*13.85),q.a,3.8,7.5)
  cercanos=sorted((float(a.distance(v.huella)),v.ref)for v in pieza.values()if v.loc=='B'and v!=q)
  assert cercanos[0][0]>.34
  granero.append(dict(lado=lado,paso=[3.8,7.5],proximos=cercanos[:4]))
 q=pieza['Ps2'];pasillos=[]
 for x,z,w,d in [(0,0,4.15,28.),(0,0,13.,2.7),(0,10.05,13.,1.78),(0,-10.,13.,1.78)]:
  a=rect(q.rel(x,z),q.a,w,d)
  distancia=min(a.distance(v.huella)for v in pieza.values()if v!=q and v.loc=='P')
  assert distancia>.04
  pasillos.append(dict(centro=q.rel(x,z),ancho=w,fondo=d,libre=distancia))
 bomba=next(p for p in pieza.values()if p.loc=='U'and 'pump'in p.k)
 cerca=min((float(bomba.huella.distance(p.huella)),p.ref)for p in pieza.values()if p.uso=='cerca'and p.loc=='U')
 carga=read(D0/'maniobra.json')
 assert hit['lotes'][-1]['giro_camion']==carga['carga']
 playas={k:len(v)for k,v in carga['salidas'].items()}
 assert sum(playas.values())==7
 coches=[n for n,_,_ in CURSOS];slopes={k:v[0]for k,v in rasantes(h).items()if k in coches}
 assert len(slopes)==12
 album=read(OUT/'Baltic-Visitas.json')
 assert album['B']['mapa']==meta['mapa'] and album['B']['addons']==meta['archivos']
 a={p['id']:p for p in album['A']['tomas']}
 dup=[p['id']for p in album['B']['tomas']if p['id'] in a and p['real']==a[p['id']]['real']and p['target']==a[p['id']]['target']]
 assert len(dup)==15
 return dict(mapa=meta['mapa'],mundo=meta['mundo'],localidades=porzona,obj_por_uso=Counter(p['uso']for p in reg.values()),
  pasadas=dict(originales=len(antes),revision=len(reg),matrices_ajustadas=revisiones,tolerancia_componente=1e-5,ids_internos_renumerados=ids,preexistentes_retocados=sueltos,follaje_bajo=ramas),
  vecino_en_metros=vecindad,recorridos=dict(exteriores=len(reales),reservas=len(lotes),celdas=[.27,.32],radio=.46,accesos_propuestos_a_pie=playas,
   incidencias=inc['incidencias'],por_uso=Counter(v['tipo']for v in reales),rodadura_pendiente_max_en_eje=slopes),
  granero=granero,cobertizo=pasillos,bomba_a_valla=cerca,tomas_misma_posicion_y_objetivo=dup,comentario='Los recorridos y giros son geométricos. Las fotos son visitas con personaje teletransportado. No se midieron FPS de render ni se hizo una ronda de conducción.')
if __name__=='__main__':
 t=reunir(Path(sys.argv[1]));save(Path(sys.argv[2]),t)
 print(t['pasadas'],[(k,v['objetos'],v['salidas_a_calle'])for k,v in t['localidades'].items()])
