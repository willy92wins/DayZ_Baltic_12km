from embarcaderos import *
from dibuja_costera import tierra
lugares={'P01':'Golfo de Finlandia','P06':'Ládoga','P09':'Golfo de Finlandia','P22':'Peipus','P26':'Ilmen','L0091':'Golfo de Finlandia'}
def guardar():
 lag=Lagunas();fichas={}
 for nombre,c in lag.sites.items():
  g=read(D/'bajadas'/(nombre+'.json'))
  n=g['cota']
  assert n==busca[nombre][0]and g['id']==nombre
  p=np.vstack([g['puntos'],g['playa']])
  assert np.linalg.norm(np.array(c['p'])-p[0])<.001 and sh.is_simple(sh.LineString(p))
  assert abs(sh.length(sh.LineString(p))-g['distancia'])<.0055
  fuera=equi(p,.061);k=celda(*fuera.T);uv=grid(*fuera.T)
  assert not (lag.prot[k]|lag.asfaltos['tren'][uv]|lag.asfaltos['vial'][uv]).any()
  y0,y1,y2=lag.niveles(fuera)
  assert np.max(abs(tierra(lag.t,fuera)-y0))<1.e-8
  assert np.min(y0-np.maximum(y1,y2))>-.002 and abs(y0[-1]-n)<.001
  radio=np.linalg.norm(p-p[0],axis=1).max()+23.
  ids=np.array(lag.lista.query_ball_point(p[0],radio),int)
  x=raices[ids].copy();x[:,::2]=lag.copas[ids]
  v=silueta(ids,x,max_alt=2.6)
  copa=bajo(ids,2.25);coords,inds=sh.get_coordinates(copa,return_index=True)
  ramas=sh.set_coordinates(copa,coords+(x-xz3(ids,x))[inds,::2])
  traza=sh.LineString(p)
  minimos=[sh.distance(traza,s).min(initial=8.)for s in (sh.points(x[:,::2]),v,ramas)]
  assert np.max(abs(np.asarray(minimos)-np.asarray(g['libre_m'])))<.003 and minimos[0]>1.63 and minimos[1]>.935 and minimos[2]>.635
  frente=np.array(g['playa']);r=(np.array(g['final'])-frente)/20.
  assert abs(np.linalg.norm(r)-1.)<1.e-10
  eje=np.linspace(0.,20.,401)
  q=frente+eje[:,None]*r
  dg=[]
  for margen in np.linspace(-1.4,1.4,15):
   pos=q+margen*np.array([-r[1],r[0]])
   f,a,b=lag.niveles(pos)
   dw=a-f
   assert abs(a[80:]-n).max()<.002 and np.min(dw[80:])>0. and b[80:].max()<n-.05
   dg.append(dw)
  z=np.asarray(dg)
  assert np.max(abs(z[7,::20]-np.array(g['calado'])))<.0005
  assert z[7].min()>-.002
  min12=float(z[:,240:].min());min4=float(z[:,80:].min())
  print(nombre,p[0],frente.round(2),np.round(minimos,3),'profundidad',np.round([min4,min12],4),'desnivel',round(y0[-1]-y0[0],2),flush=True)
  assert min12>.35 and min4>.08
  s=np.asarray(g['calado'])
  datos=dict(id=nombre,nombre=c['nombre'],masa=lugares[nombre],opcion='A',referencia=c['p'],distancia=g['distancia'],plano=g['puntos'],agua=g['playa'],
    largo_costa=g['ultimo_m'],fin=g['final'],nivel=n,margen=round(g['margen'],3),pendiente=g['pendiente'],inclinacion=g['final_pct'],
    calado=s.round(4),a4=round(min4,4),a12=round(min12,4),libre=np.array(minimos).round(3),desnivel=round(y0[-1]-y0[0],3))
  fichas[nombre]=datos
 assert set(fichas)==set(lugares)
 tabla=dict(wrp=read(lag.root/'wrp.json')['wrp'],puntos=fichas,metodo='Recorrido orientativo desde el centro A. El último segmento llega hasta la intersección del terreno con el agua a la cota nominal. Medición del fondo cada 5 cm sobre 15 paralelas en 2,8 m de anchura. Sin simulación de oleaje, prueba de lancha, infraestructura ni obras.')
 save(E/'bajadas.json',tabla)
def xz3(ids,x):
 r=x.copy();r[:,::2]=xz[ids]
 return r
if __name__=='__main__':guardar()
