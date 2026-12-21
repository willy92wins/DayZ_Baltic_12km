"""Plan de visita, solo en primera persona. Ajuste al hueco libre más próximo a la posición elegida."""
from control_z import *
FOTOS={
 'G':[
  ('Juegos y quiosco al entrar en el parque',(-14,-3),(-4,18,1.98)),
  ('El solar de la galería desde la alameda',(-6,13),(-13,40,1.85)),
  ('La horquilla y los jardines desde el norte',(-14,38),(-8,12,2.1)),
  ('Las villas del paseo al tren',(18,24),(27,-6,3.8)),
  ('La calle baja y el primer bloque',(-2,-56),(16,-37,3.95)),
  ('La curva del colmado',(4,-76),(-18,-92,2.85)),
  ('La taberna y su patio',(15,-81),(39,-74,2.7))],
 'L':[
  ('Desde la ribera hacia la feria',(-2,44),(-25,48,3.45)),
  ('Hueco de la nave entre los puestos',(-49,48),(-53,73,2.07)),
  ('De la puerta futura a la plaza',(-52,70),(-49,47,3.7)),
  ('El acceso de reparto y la taberna',(-26,95),(-57,98,2.6)),
  ('Las cocheras de poniente',(-98,43),(-107,67,2.83)),
  ('Entre dos calles de talleres',(-87,38),(-61,36,3.26)),
  ('Las casas de madera y los huertos',(-42,29),(-72,23,3.06))],
 'N':[
  ('Calle de los gremios',(-45,18),(-70,31,3.5)),
  ('El pozo ante el solar de la lonja',(-85,35),(-109,44,2.3)),
  ('Desde el soportal hacia la esquina',(-107,48),(-97,21,4.35)),
  ('A lo largo del frente de tiendas',(-130,0),(-139,32,3.76)),
  ('Las traseras de los talleres',(-119,72),(-91,82,2.16)),
  ('Pasaje de la lonja',(-82,60),(-91,37,2.83)),
  ('El taller del restaurador y el arrabal',(6,-25),(-18,-9,2.1))]}
def posiciones(ciudad,datos):
 s=ciudad.s;v=[]
 fijos=[g for j,(t,g)in s.fijos.items()]
 altas=[casco(d)for d in datos if 'casco'in d]
 inmo=sh.STRtree(fijos+altas)
 alto=sh.STRtree([g for j,(t,g)in s.fijos.items()if ('house'in N[s.row(j)['model']]or 'bridge'in N[s.row(j)['model']])]+[casco(d)for d in datos if 'salidas'in d or d.get('clase_urbana')=='anexo'])
 t={d['id']:d for d in datos if 'antes'in d}
 for p,r,x in zip(s.xz,s.rad,s.verde):
  q=np.array(t[x['ids']]['raiz'][::2])if x['ids']in t else p
  if norm(q-s.p)<195:v.append([*q,max(r[0],r[1]*.83)])
 for d in datos:
  if d['uso']=='vegetación':
   r=tipo_veg(N.index(d['path']));v.append([*d['raiz'][::2],max(r[0],r[1]*.83)])
 return inmo,alto,np.array(v)
def elegir(c,z,toma,num):
 nombre,feet,target=toma;origen=c.o+feet;meta=c.o+target[:2];at=[meta[0],float(elev(meta))+target[2],meta[1]]
 ti,ok,veg=z
 j=np.arange(370);a=2.39996323*j
 ps=origen+.318*np.sqrt(j[:,None])*np.stack([np.cos(a),np.sin(a)],axis=1)
 piy=sh.points(ps)
 ids=ti.nearest(piy);m=sh.distance(ti.geometries[ids],piy)
 corte=veg[norm(veg[:,:2]-origen)<60.]
 w=(norm(ps[:,None,:]-corte[None,:,:2])-corte[None,:,2]).min(1)
 g=elev(ps);dt=np.ptp(elev(ps[:,None,:]+np.array([[.66,0],[-.66,0],[0,.66],[0,-.66]])),axis=1)
 mov=norm(ps-origen)
 mask=(w>1.17)&(m>1.45)&(g>1.4)&(dt<.139)&(calidad(ps)==0)
 assert mask.any(),(num,m.max(),w.max(),dt.min())
 coste=mov+.19*dt-.09*np.minimum(m,3.8)-.09*np.minimum(w,4.)
 # Penalizar un objeto opaco cerca del jugador en el centro y en las dos diagonales.
 iz=un(meta-origen)@giro(90.)
 risk=np.zeros(len(ps))
 lateral=0
 for side in (-.34,0.,.34):
  dx=un(meta-ps+side*norm(ps-meta)[:,None]*iz)
  rayos=ps[:,None,:]+dx[:,None,:]*np.arange(1.,13.,1.)[None,:,None]
  test=sh.points(rayos)
  ed=sh.distance(ok.geometries[ok.nearest(test.ravel()).reshape(test.shape)],test)
  arb=np.vstack([(norm(uv[None,:,:]-corte[:,None,:2])-corte[:,None,2]*.74).min(0) for uv in rayos])
  pen=np.maximum(0,(np.minimum(ed,arb)<.18)*(12-np.arange(1.,13.)))
  risk+=pen.max(1)*(.44 if side else 1.33)
 i=np.argmin(np.where(mask,coste+risk,1.e5))
 pp=ps[i];pos=[pp[0],g[i],pp[1]];vid='V%02d'%num
 print(vid,c.k,np.round(pp-c.o,1),round(m[i],1),round(w[i],1),round(risk[i],2))
 return [vid,NOMBRES[c.k]+' · '+nombre,pos,at],dict(id=vid,ref=c.r.ref,sector=K[c.k],ground=g[i],support=0.,geo=m[i],vegetacion=w[i],clear=min(m[i],w[i]),desnivel=dt[i],distancia=norm(pp-meta),k=c.k,nombre=nombre,riesgo=risk[i])
def preparar(nativo):
 root=T/nativo;es=nativo.startswith('plan')
 if es:
  x=read(root/'obra.json');datos=x['nuevos']+x['cambios']
 else:
  datos=read(root/'registro.json')+read(root/'ajustes.json')
  assert sha(root/'final'/WRP)==read(root/'wrp.json')['wrp']==read(root/'accesos.json')['mundo']
 todas=[];aux=[]
 for k in K:
  c=Ciudad(k);z=posiciones(c,[d for d in datos if d['k']==k])
  for toma in FOTOS[k]:
   f,a=elegir(c,z,toma,len(todas)+1);todas.append(f);aux.append(a)
 if not es:save(root/'camaras.json',dict(mundo=read(root/'wrp.json')['wrp'],fuente=sha(F/'vistas_z.py'),filas=todas,datos=aux))
 else:save(T/'datos/estudio.json',dict(filas=todas,datos=aux))
if __name__=='__main__':preparar(sys.argv[1])
