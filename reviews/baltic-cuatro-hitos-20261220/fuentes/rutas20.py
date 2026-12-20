from pasos20 import *
def giros():
 for s in (-1,1):
  x=1.1*s
  yield K,'Control '+('norte'if s<0 else 'sur'),[[0,-46.2],[0,-25.13],[x,-20.3],[x,-10.07],[0,-6.14],[0,9.21],[0.,22.86],[0.,25.21]]
  yield A,'Andén '+('norte'if s<0 else 'sur'),[[s*14.37,-5.47],[s*7.74,-5.47],[s*7.22,-6.23],[s*.88,-6.22],[0.,-6.24],[0.,-3.54],[0.,2.82],[0.,3.41]]
  yield S,'Nave '+('babor'if s<0 else 'estribor'),[[s*1.31,-8.963],[s*1.31,-6.49],[s*1.47,-5.21],[s*1.924,-3.11],[s*1.961,2.44],[s*1.317,4.145],[s*1.31,7.36],[s*1.47,8.52]]
 yield G,'Patio y ahumadero',[[11.1,-.11],[6.68,-1.27],[2.43,-1.23],[1.81,-.95],[1.76,2.77]]
 yield M,'Vestíbulo a vía',[[.36,-11.8],[0,-8.1],[0.,-2.23],[3.56,-.63],[5.92,-.62],[8.22,2.5],[8.22,8.65],[8.46,10.76],[7.82,13.94]]
 yield M,'Acceso secundario',[[21.823,8.74],[20.331,9.83],[17.071,9.8],[16.18,9.8]]
 yield V,'Izba',[[2.412,-9.6],[2.36,-5.24],[2.36,-.81],[.28,-.73],[-1.,1.02]]
 p=np.array([[-.75,-3.64],[-.75,-2.16],[-.75,-1.1],[.12,-.36]])@giro(-45.)+[-11.56,2.52]
 yield V,'Banya',p
 yield K,'Patio y rodeo',senda('K',3,.63)[0]
 yield G,'Camino al lago',senda('G',1,.51)[0]
 yield S,'Bajada de la playa',senda('S',1,.42)[0]
def estudio():
 datos=[]
 for l,et,q in giros():
  datos.append(recorrido(l,q,et))
 g,n,w,v=obra(S)
 m,f=pkc.vecino(g,n,np.array([[4.43,.56]]),[.112])
 print('negativo',m[0],f[0],flush=True)
 assert m[0]<.16 and f[0]=='Entorno.S'
 return dict(mundo=read(DIR/'wrp.json')['wrp'],control=f[0],distancia=float(m[0]),recorridos=datos)
if __name__=='__main__':
 d=estudio()
 if len(sys.argv)>1:save(DIR/sys.argv[1],d)
