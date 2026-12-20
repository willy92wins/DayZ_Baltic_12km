"""Galería portátil para el juego y las vistas de montaje. El plano abre los originales completos."""
from plano_plaza import dibujar
from revision_plaza import VISTAS
from arrabal import *
def num(x):return ('%.1f'%x).replace('.',',')
def crear():
 toma=read(E/'tomas.json');antes=read(E/'comparacion.json')
 # La revisión del .blend reabierto y la copia de entrega comparten exactamente las mismas vistas.
 estudio=read(OUT/'Estudio/estudio.json')
 assert estudio['visual_assessment']['status']=='accepted'
 assert estudio['artifact']['sha256']==read(E/'inspection.json')['saved_file_sha256']
 destino=OUT/'Estudio/revision.json'
 if destino.exists():
  copia=read(destino)
  assert copia['views']==estudio['views'] and copia['artifact']['sha256']==estudio['artifact']['sha256']
 pase=read(E/'ensayo.json')
 m=toma['series'][-1]
 s=pase['prueba'];VISITA=pase['nombre']
 assert s['estado']=='IDA_Y_VUELTA'
 assert pase['run']==read(E/VISITA/'prueba.json')['run']
 guia=read(R/'vistas.json')
 principal=guia['portada']
 assert principal in antes
 foto_antes=guia['antes'];cliente=guia['fotos']
 assert set(antes)==set(foto_antes) and set(cliente)==set(toma['fotos'])
 fotos=[];hashes={};pares={}
 def sumar(n,g,t,c,p,h,pareja=None):
  assert (OUT/p).is_file() and sha(OUT/p)==h and p not in hashes
  fotos.append(dict(id=n,g=g,t=t,c=c,src=p,pair=pareja))
  hashes[p]=h
  if pareja and g=='DayZ':pares[n]=pareja
 for k in sorted(cliente):
  t,c=cliente[k]
  sumar(k,'DayZ',t,c,'DayZ/'+k+'.jpg',toma['fotos'][k]['sha256'],'A'+k[1:]if k in antes else None)
 for i,(k,(t,c)) in enumerate(VISTAS.items(),1):
  v,=[a for a in estudio['views']if a['id']==k]
  assert v['observation']==c and v['inspected']
  sumar('B%02d'%i,'Estudio',t,c,'Estudio/'+k+'.png',v['sha256'])
 for k in sorted(antes):
  t,c=foto_antes[k]
  sumar('A'+k[1:],'Antes',t,c,'antes/'+k+'.jpg',antes[k]['sha256'],k)
 assert len(pares)==4 and len(set(hashes.values()))==len(hashes)==len(fotos)==len({o['id']for o in fotos})==29
 byid={o['id']:o for o in fotos}
 assert all(byid[b]['pair']==a and byid[b]['g']=='Antes' for a,b in pares.items())
 data=[(num(r)+' m',d)for r,d in zip(s['movimiento_xz_m'],('Ida hasta el andén','Vuelta a la puerta oeste'))]+[(num(s['tiempo_s'])+' s','Tiempo total'),(str(s['hitos'])+' / 24','Puntos de paso')]
 tierra=read(E/'pasos.json')
 assert tierra['entrada']==pase['mundo']
 perfiles=tierra['huellas'];curvas=tierra['barrido']
 assert set(perfiles)==set(curvas)=={'paso','calle_quiosco'}
 assert all(np.allclose(q['envolvente'],[2.11,4.66])for q in curvas.values())
 assert all(abs(q['muestra_m']-.04)<1e-8 for q in perfiles.values())
 corto=lambda v:('%.2f'%v).replace('.',',')
 datos_via=''.join('<span><b>'+corto(v)+' '+u+'</b>'+label+'</span>'for k,n in [('paso','Lateral'),('calle_quiosco','Quiosco')] for v,u,label in [(curvas[k]['libre'][0][0],'m',n+' · margen mínimo'),(perfiles[k]['salto_mm'],'mm',n+' · desnivel máximo')])
 pie='La ida y la vuelta siguen las posiciones que registró el servidor. El jugador entró por el lateral, cruzó el vestíbulo, pisó la plaza y subió por la rampa de madera. Volvió al número 7 por el mismo camino.'
 plano=dibujar(read(E/VISITA/'traza.json'),toma['sitios'])
 variables={'FOTOS':json.dumps(fotos,ensure_ascii=False),'PORTADA':json.dumps(principal),'HASH':m['mapa'][:8],'WRP':m['mundo'][:8],'PLANO':plano,'RUEDAS':datos_via,'PIE':pie,'DATOS':''.join('<span><b>'+a+'</b>'+d+'</span>'for a,d in data)}
 html=(R/'fuentes/visor_plaza.html').read_text('utf8')
 for k,v in variables.items():
  key='%%'+k+'%%'
  assert html.count(key)==1
  html=html.replace(key,v)
 assert '%%'not in html
 d=dict(archivos=hashes,detalle=fotos,pares=pares,mapa=m['mapa'],portada=principal,antes_por_vista={k:d['zip']for k,d in antes.items()},fuentes=toma['fuentes'],ensayo=pase['mapa'],sitios=toma['sitios'])
 for p,bb in [('recorrido.svg',plano.encode()),('index.html',html.encode()),('fotos.json',enc(d)),('pasos.json',(E/'pasos.json').read_bytes())]:
  put(OUT/p,bb)
 print('Galería',len(fotos),len(pares),sha(OUT/'index.html'),flush=True)
if __name__=='__main__':crear()
