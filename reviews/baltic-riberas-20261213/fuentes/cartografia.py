from control_orillas import *
import math, io
carpeta=U/'mapas'
g=np.load(U/'alturas_finales.npy')
uniones=read(U/'uniones.json')
perfiles_n=read(U/'perfiles116.json')
nombres=dict(zip('Плюсса|Сиверсов канал|Чёрная|Oredezh|Мста|Гриб|Okhta|Тосна|Морье|Систа|Желча|Веряжка|Мшага|Суйда|Яня|Саба|Долгая|Люта|Назия|Кересть|Руя|Лемовжа|Вруда|Ящера|Равань|Курея|Тигода|Mga River|Солка'.split('|'),'Pliussa|Canal de Síversov|Chiórnaya|Orédezh|Msta|Grib|Ojta|Tosna|Morie|Sista|Zhelcha|Veriazhka|Mshaga|Suyda|Yania|Saba|Dolgaya|Lyuta|Nazia|Kerest|Ruya|Lemovzha|Vruda|Yáschera|Raván|Kureya|Tigoda|Mgá|Solka'.split('|')))
razon={'Z1':'El trazado directo pisa el margen de protección ambiental del humedal.','SU':'La vía férrea y sus apoyos cruzan el trazado directo.','SA':'La unión directa atravesaría un humedal protegido.','LE':'El paso coincide con la protección de la ruta navegable y su margen.','VR':'La unión directa atravesaría el humedal junto al corredor viario.'}
def vista_web(db,grid,win,n=601):
 x,z,r=win
 m,w,b=scene(db,grid,x,z,r,n)
 floor=np.maximum(m,b)
 step=2*r/(n-1)
 # Values above the terrain only. Background land in relief, gravel pale, sea reference blue-grey.
 dy,dx=np.gradient(floor,step)
 light=(.56*dy+.53*dx+.64)/np.sqrt(1+dx*dx+dy*dy)
 d=nd.gaussian_filter(floor,3.8/step)-floor
 shade=np.clip(.99+.47*(light-.64)-.071*np.clip(d,-.8,1.3),.52,1.20)
 col=np.zeros((n,n,3),'f4')
 rel=np.clip(.53+(floor-np.median(floor))*.076,0,1)
 for i,(l,h) in enumerate([(200,161),(193,177),(146,134)]):
  col[:,:,i]=l+rel*(h-l)
 col=np.where((b>m)[:,:,None],[217,200,172],col)*shade[:,:,None]
 exposed=(w>floor+.001)
 water=np.clip((w-floor)/.68,.0,1)**.69
 col=np.where(((.75>floor+.001)&(w<=.75))[:,:,None],[97,135,171],col)
 col=np.where((exposed&(w>.75))[:,:,None],np.array([113,204,186])-water[:,:,None]*[98,97,67],col)
 return Image.fromarray(np.clip(col,0,255).astype('u1'))
def clases(n):
 if n==105:return 'Revisar',[],'Las superficies de contacto llegan a tocarse en el borde de la grava. El ancho útil en ese punto sigue sin confirmar.'
 if n==106:return 'Revisar',[],'El contacto continúa. Hay fragmentos en el modelo visible del Tigoda y falta comprobar cómo se ven en el juego.'
 if n in through:return 'Desvío',[],'Hay agua continua por un trazado que se aparta de los perfiles históricos en esta ventana.'
 if n in terminal:return 'Extremo',[],'Solo se reconoce un extremo o un margen del curso. No se ha identificado una segunda orilla del mismo tramo que deba enlazarse.'
 if n in low:return 'Cota baja',[],'La posible continuación cae en una zona baja o húmeda. La referencia de 0,75 m no permite determinar el nivel del agua en DayZ.'
 ks=[keyid(n,i)for i in range(len(cases[n])-1)]
 if ks[0] in razon:return 'Protegido',ks,razon[ks[0]]
 other={5:'El perfil 100 del Kureya señala el mismo corte.',100:'Es la misma unión que la del perfil 5 de Pliussa.',17:'El perfil 19 señala este mismo corte.',19:'Es la misma unión que la del perfil 17.',20:'Se han unido los tres tramos siguiendo la curva entre las raíces.',27:'El agua ya cubría los márgenes de la diagonal. Se retocó el encuentro entre las dos orillas.',43:'Se conservó la cota del agua en el encuentro con el lecho de grava.',44:'Se conservó la cota del agua en el encuentro con el lecho de grava.',101:'El último enlace continúa con dos márgenes hasta el cauce estrecho.'}
 return 'Reparado',ks,'Hay continuidad en la superficie visible y en la de contacto. '+other.get(n,'')
def tabla():
 registros=[]
 counts=Counter()
 for grupo in zones1:
  n=grupo[0]['n'];cl,ks,nota=clases(n)
  info=[perfiles_n[p['n']-1] for p in grupo]
  assert all(t['n']==p['n'] for t,p in zip(info,grupo))
  nombre=nombres[grupo[0]['nombre']]
  for p,t in zip(grupo,info):
   t['clasificacion']=cl;t['zona']=n;t['nombre_es']=nombre;t['cortes']=ks
  x,z,r=bounds(grupo,75)
  if ks:
   q=np.array([a for p in grupo for a in [[p['x'],p['z']]]]+[uniones[k][side]for k in ks for side in ['ini','fin']])
   x,z=np.mean([q.min(0),q.max(0)],axis=0).round().astype(int).tolist()
   r=int(np.ceil(np.ptp(q,axis=0).max()*.5))+40
  segments=[]
  for p in grupo:
   a=aix[p['ix']]
   segments.append([p['n'],*[list(np.round(a[:2]+s*a[4:6],3))for s in (-15,15)]])
  if n in [71,87]:nota+=' En el perfil '+str(n)+' aparece una cara visible sin contacto en la propia franja de referencia. La diferencia ya existía en el mapa anterior.'
  registros.append(dict(n=n,rango=stem(grupo),rio=nombre,original=grupo[0]['nombre'],eje=grupo[0]['cauce'],marca=cl,cortes=ks,nota=nota.strip(),ventana=[x,z,r],tramos=segments))
  counts[cl]+=len(grupo)
 print('perfiles',dict(counts))
 assert len(registros)==73 and sum(counts.values())==116
 assert len(uniones)==19 and len(razon)==5 and set(uniones)-razon.keys()==set(fixes.values())
 check={k:s for k,s in uniones.items() if s['visible']['unida'] and s['contacto']['unida']}
 assert set(check)==set(fixes.values())
 for k,s in uniones.items():
  assert s['previa_visible_separada']
  for layer in ['contacto','visible']:
   assert min(s[layer]['solape'])>0
   if k in check:assert max(s[layer]['distancias'])<.002
   else:assert not s[layer]['unida']
 for key in ('firme','tren','apoyos','reserva','humedal','ambiental','navegable'):
  assert not (fixed[key]&(g!=g0)).any()
 assert not ((pisos(g)>6*np.tan(np.deg2rad(35)))&(pisos(g0)<=6*np.tan(np.deg2rad(35)))).any()
 bordes=read(U/'bordes.json')
 assert len(bordes)==12 and all(a['raices']==0 and max(a['bordes'])==0 and max(max(t) for t in a['diferencias'].values())<.0001 for a in bordes.values())
 assert not any(t['antes'] for t in perfiles_n)
 # Confirm the two existing visual exceptions against the unchanged source faces.
 old=Visual('vista')
 for n in (71,87):
  p=pts[n-1];mid=aix[p['ix']];line=mid[:2]+np.linspace(-15,15,121)[:,None]*mid[4:6];win=(*mid[:2],25)
  assert np.max(np.maximum(lamina(old.local('laminas',*win),line),.75)-np.maximum(lamina(old.local('lechos',*win),line),suelo(g0,*line.T)))>0
 reg=dict(relieve_sha=hashlib.sha256(g.tobytes()).hexdigest(),perfiles=len(perfiles_n),ejes=len(set(p['cauce']for p in perfiles_n)),zonas=len(registros),perfiles_por_tipo=counts,zonas_por_tipo=Counter(a['marca']for a in registros),cortes=len(uniones),reparados=len(check),pendientes=razon,tramos_metros=round(sum(a['metros']for a in check.values()),3),perfiles_con_contacto=sum(t['contacto'] for t in perfiles_n),perfiles_con_agua_visible=sum(t['visible'] for t in perfiles_n),nodos=int((g!=g0).sum()),bajada_maxima_m=round(float(np.max(g0-g)),3),cambios_por_mascara={k:int(np.sum(m&(g!=g0)))for k,m in fixed.items()},celdas_nuevas_sobre_35=0,modelos=19)
 for f,data in [('resumen',reg),('puntos',perfiles_n),('zonas',registros)]:save(U/(f+'.json'),data)
 return registros
def imagenes(registros):
 carpeta.mkdir(exist_ok=True)
 d0=Visual('vista');_,d1=compiled()
 # Extra close-ups use the same height fields and the same model triangles as the 73 complete windows.
 focus={'A':(2041,5273,53),'B':(8151,11291,64),'C':(10108,8490,32),'D':(7796,6696,98),'E':(11311,6633,37),'F':(3092,4095,54)}
 for k,s in [*focus.items(),*[(str(a['n']),a['ventana'])for a in registros]]:
  side=801 if k in focus else 563
  for i,(db,grid) in enumerate(((d0,g0),(d1,g))):
   path=carpeta/f'{k}-{i}.webp'
   if not path.exists() or (i==1 and k in ('17','19','101','105','E')):
    img=vista_web(db,grid,s,side)
    img.save(path,format='WEBP',lossless=True,method=2)
  if k in focus or int(k)%10==0:print(k,s)
 save(U/'detalle.json',focus)
if __name__=='__main__':imagenes(tabla())
