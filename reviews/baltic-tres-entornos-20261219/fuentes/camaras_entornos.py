"""Repetir encuadres con los mismos ejes de la versión jugada y sumar seis detalles a pie."""
from pasos_entornos import *
from camaras_hitos import proyecta
PARES=(1,2,4,19,6,7,11,20,13,14,15,18,24)
NUEVA={
 25:('B01','El aparcabicis del ala baja',(-19.529,-15.473),(-17.841,-12.355,.957)),
 26:('B01','Utilería del teatro en el callejón',(2.117,17.124),(7.13,13.479,.934)),
 27:('U01','Secado de defensas y cabos',(-10.52,11.507),(-7.158,8.751,.806)),
 28:('U01','El paseo por debajo de la torre',(13.743,-12.399),(7.382,-11.134,1.093)),
 29:('U02','Puesto de medición de la madera',(-9.01,-13.212),(-12.28,-8.29,1.01)),
 30:('U02','Seis metros de pino',(6.63,-13.887),(11.542,-8.959,1.073))}
PRINCIPALES={'V%02d'%i for i in [*PARES,*NUEVA]}
def tomas(src,sel=None,strict=True):
 prueba=read(FASE/'evidencia/tomas.json')
 assert {x['mapa']for x in prueba['series']}=={MAP}
 sel=set(sel or PRINCIPALES)
 assert 0<len(sel)<=19 and sel<=PRINCIPALES
 pre=read(src/'seleccion.json')
 wr=read(src/'wrp.json')
 reg=read(src/'registro.json')
 fr=read(src/'pasos.json')
 assert wr['wrp']==fr['entrada'] and code(suelo().tobytes())==wr['alturas']
 con=Z/pre['modelos']
 points=[];aux=[]
 for k in IDS:
  v=vecinos(k);h=MAT[k]
  u,=[q for q in reg if q['ref']==k]
  n=con/'native/output'/Path(u['path']).name
  assert sha(n)==u['sha']
  m=native(n.read_bytes());mat=np.asarray(u['matrix'])
  a,t=sitio_pisadas(k,mat,m);b=fisica(k,mat,m)
  apoyo=a[t];sol=sh.union_all([g[0]for g in b])
  for i in [*PARES,*NUEVA]:
   n='V%02d'%i
   if n not in sel:continue
   if i in PARES:
    q=prueba['etiquetas'][n];r=prueba['fotos'][n]
    if q['zona']!=k:continue
    xy=np.array(r['pies'])[::2];uv=dentro(k,xy)
    target=np.array(r['foco']);titulo=q['titulo']
    assert np.max(abs(xy-red(k,uv)))<1.e-5
   else:
    zona,titulo,base,dest=NUEVA[i]
    if zona!=k:continue
    xy=red(k,base);uv=np.asarray(base);target=proyecta(dest,h)
   g=float(coords(suelo(),xy))
   pos=sh.Point(uv)
   ang=np.arange(0,np.pi*2,.24)
   test=np.vstack([uv,uv+.285*np.c_[np.sin(ang),np.cos(ang)]])
   zs=nivel_modelo(test,apoyo)+h[10];ter=altura(k,test)+h[10]
   nivel=np.maximum(ter,zs)
   y=float(nivel[0]);support=ALTAS[k] if zs[0]>g else 0
   if i in PARES:assert abs(y-r['pies'][1])<.061
   clear,s=min((pos.distance(z['vis']),s)for s,z in v.items()if z['tipo'] not in ('calle','agua')and not z['vis'].is_empty)
   proximo=min(clear,sol.distance(pos))
   feet=np.array([xy[0],y,xy[1]]).round(7)
   q=sh.LineString([uv,dentro(k,target[::2])])
   oculto=[(s,round(pos.distance(z['vis']),2))for s,z in v.items()if z['tipo']not in ('calle','agua')and s!=k and z['tope']+h[10]>g+1.23 and q.intersects(z['vis'])]
   print(n,feet.round(3),round(clear,3),s,'añadido',round(sol.distance(pos),2),'apoyo',support,'desnivel',round(np.ptp(nivel),3),oculto[:4],flush=True)
   if strict:assert proximo>.412 and 1.3<g<10 and g-.02<=y<g+.06 and np.ptp(nivel)<.15,(n,g,y,proximo)
   points.append((n,titulo,feet.tolist(),target.tolist()))
   aux.append(dict(id=n,sector=k,ground=g,clear=proximo,support=support,local=uv,other=oculto,anterior=n if i in PARES else None))
 assert len(points)==len(sel)
 return points,aux
if __name__=='__main__':tomas(Z/sys.argv[1],strict=False)
