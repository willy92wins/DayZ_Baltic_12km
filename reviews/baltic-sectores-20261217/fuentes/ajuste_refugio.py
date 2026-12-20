from tallar_sur import *
from ramaje import bajo
from paso_limpio import silueta
def refugio(root):
 o=Curso(s13);t=np.load(root/'altura_prueba.npy');r=np.load(root/'S13d-lectura.npz')
 lotes=read(D/'D1/reparto4.json');v=next(x for x in lotes if x['id']=='P23');old=np.array(v['p']);p=np.array([3782.,2224.25])
 f=np.array(v['enlace'])
 a=equi(np.vstack([p,f]),.05)
 w=Plano(r['vista']);g=Plano(r['gravaV'])
 q=celda(*a.T)
 for k in ('humedal','reserva','apoyos','navegable','tren','firme','isla'):assert not np.any(campo[k][q])
 terreno=suelo(a,t)
 assert (terreno>g.top(a)).all()and min(w.dist(a,32.))>12.
 agua=w.dist(p[None,:],38)[0]
 around=np.stack(np.meshgrid(np.arange(-6,7,2),np.arange(-6,7,2)),-1).reshape(-1,2)
 patio=p+around
 h0=suelo(patio,t)
 assert np.ptp(h0)<1.30 and min(w.dist(patio,30))>6.
 # El cuadro de 12 m mide el desnivel del entorno. Reservar un área central de 8 × 8 m en tierra firme y respetar la grava de la esquina.
 terra=np.maximum(h0,g.top(patio));assert np.ptp(terra)<1.3
 dl=np.arange(-4,4.01,.10);patio_util=p+np.stack(np.meshgrid(dl,dl),-1).reshape(-1,2)
 yf=suelo(patio_util,t)
 assert (yf>g.top(patio_util)).all()and min(w.dist(patio_util,32.))>9.
 line=sh.LineString([p,f])
 pp=o.plantas[:,::2];xs=o.indice
 vecinos=leng(pp-p)
 assert min(vecinos)>8.
 pies=np.min(sh.distance(line,sh.points(pp)))
 fis=np.min(sh.distance(line,silueta(xs,o.plantas,max_alt=2.6)))
 hoja=bajo(xs,2.25);coords,inds=sh.get_coordinates(hoja,return_index=True)
 ramas=sh.set_coordinates(hoja,coords+(pp-xz[xs])[inds])
 rama=np.min(sh.distance(line,ramas))
 print('entrada',min(vecinos),pies,fis,rama,agua,np.ptp(h0),min(w.dist(a,32.)),flush=True)
 assert fis>1.02 and rama>.94 and pies>2.54
 grad=max(abs(np.diff(terreno))/np.maximum(leng(np.diff(a,axis=0)),1.e-6))
 assert grad<.145
 paso=sh.LineString(caminos()[s13])
 assert paso.distance(sh.Point(p))>8 and paso.distance(sh.Point(f))<.025
 f0=cKDTree(np.vstack([equi(p,2.)for p in atlas['tracks']]))
 assert abs(f0.query(old)[0]-v['ferro'])<.1
 cambio=dict(p=p,y=round(float(suelo(p[None,:],t)[0]),3),acceso=round(float(line.length),1),delta=round(float(leng(p-v['ref'])),1),desnivel=round(float(np.ptp(h0)),3),
  pendiente=round(float(grad*100),1),ferro=round(float(f0.query(p)[0]),1),agua=round(float(agua),1),orientacion=round(float(np.degrees(np.arctan2(*(f-p))))%360,1),
  tramo=[p,f],paso_libre=round(min(fis,8.),2),ramaje=round(min(rama,8.),2),raiz_min=round(min(pies,8.),2),
  nota=v['nota']+' La entrada discurre a más de 12 m del arroyo. Usar el centro de 8 × 8 m y conservar la grava de la esquina noroeste.')
 grupos=['conifera','frondosa','matorral','carrizo','tronco']
 def censar(pt):return [int(np.sum((leng(pp-pt)<=30.)&(tipos[xs]==k))) for k in grupos]
 save(E/'ajuste_P23.json',dict(cuadro8_desnivel=np.ptp(yf),relieve_12_con_grava=np.ptp(terra),original=old,propuesta=cambio,grupos=grupos,antes=censar(old),despues=censar(p),agua_entrada=min(w.dist(a,32.)),agua_patio=min(w.dist(patio,32.)),desnivel_anterior=np.ptp(suelo(around+old,t)),desplazamiento=leng(p-old)))
if __name__=='__main__':refugio(D/sys.argv[1])
