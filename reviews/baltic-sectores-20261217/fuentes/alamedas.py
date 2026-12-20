from acceso_fino import *
from respaldo_temporal import real
class Laderas:
 def __init__(self):
  self.t=np.load(D/'cauces6/altura_prueba.npy');self.urb=read(D/'G1/llegadas4.json')
  self.puntos={s['id']:s for s in read(D/'G1/reparto4.json')}
  a=xz.astype(float)
  with np.load(D/'D1/vegetacion.npz')as u:
   ix=u['planta'][u['traslado']];a[ix]+=(u['nuevo'][u['traslado']].astype(float)-u['antes'][u['traslado']])[:,::2]
  self.a=a;self.troncos=(tipos=='conifera')|(tipos=='frondosa')|(tipos=='tronco')
  self.arbol=cKDTree(a)
  self.protegida=rv|hum|campo['navegable']|campo['apoyos']
  self.cruces=read(D/'ramales.json')['cruces']
  self.pasos=[np.array(s['p'])for s in read(D/'pasos.json')if s['tratamiento']=='paso peatonal']
  self.piedra=np.array(self.pasos+[np.asarray(j['centro'])for j in self.cruces.values()])
  self.agua=vigente()['agua']|vigente()['orillas']
  self.rail=mascara2()['tren'].copy();self.via=self.rail.copy()
  t=Image.new('L',(6144,6144));d=ImageDraw.Draw(t)
  for g in caminos().values():d.line(convertir(g),2,width=2)
  for q in read(D/'G1/lineas.json')['pistas']:d.line(convertir(q),1,width=2)
  self.red=np.array(t)
  for p in self.piedra:
   i,j=grid(*p);z,x=np.mgrid[-5:6,-5:6]
   if i<6 or j<6 or i>6137 or j>6137:continue
   cruz=(z*z+x*x<=24)&(self.red[i-5:i+6,j-5:j+6]>0)
   self.via[i-5:i+6,j-5:j+6]&=~cruz
 def tramo(self,k):
  return Sendero(self,k)
class Sendero:
 def __init__(self,a,k,ids=None):
  e=a.urb[k]
  self.k=k;self.orig=e;self.p=p=np.array(e['p']);self.a=a
  self.pts=equi(p,.5)
  if ids is None:
   todos=a.arbol.query_ball_point(self.pts,19.)
   ids=np.unique(np.array([x for r in todos for x in r],int))
  w=raices[ids].copy();w[:,::2]=a.a[ids]
  self.plantas=ids;self.perfil=silueta(ids,w,max_alt=2.6)
  hojas=bajo(ids,2.25);coords,inds=sh.get_coordinates(hojas,return_index=True)
  self.hojas=sh.set_coordinates(hojas,coords+(a.a[ids]-xz[ids])[inds])
  self.pies=sh.points(a.a[ids])
  self.muros=[sh.STRtree(z) for z in (self.pies,self.perfil,self.hojas)]
 def muestra(self,q):
  return np.stack([distancias(t,sh.points(q),8.)for t in self.muros],1)
 def mascara(self,q):
  g=grid(*q.T)
  return self.a.agua[g]|self.a.via[g]|self.a.protegida[celda(*q.T)]
 def diagnostico(self,p):
  r=sh.LineString(p);ix=self.plantas
  base=sh.distance(self.pies,r);tronco=sh.distance(self.perfil,r);ram=sh.distance(self.hojas,r)
  p0=equi(p,.10);g=grid(*p0.T);m=self.mascara(p0)
  top=suelo(p0,self.a.t);c=cum(p0)
  pen=abs(np.diff(top))/np.maximum(np.diff(c),.000001)
  hit=np.where((base<1.6)|(tronco<.92)|(ram<.59))[0]
  entry=self.a.rail[g]
  cr=self.a.piedra[cKDTree(p0).query(self.a.piedra)[0]<3.2]
  props=dict(pies=self.a.troncos[ix[base<1.6]].sum(),otros=(~self.a.troncos[ix[base<1.6]]).sum(),altura=np.ptp(top),metros=c[-1],pasos=cr,
   tronco=tronco.min(initial=8.),raiz=base.min(initial=8.),ramaje=ram.min(initial=8.),invasion=m.sum(),via=entry.sum(),maxima=pen.max()*100.,proporcion=np.mean(self.a.red[g]>0)*100.)
  vals=[(round(float(sh.line_locate_point(r,self.pies[j])),1),str(tipos[ix[j]]),*np.round([base[j],tronco[j],ram[j]],1))for j in hit]
  return props,vals
 def informe(self,p):
  f,z=self.diagnostico(p)
  print(self.k,'mínimos',np.round([f['raiz'],f['tronco'],f['ramaje']],2),'inv',f['invasion'],'tren',f['via'],'pen',round(f['maxima'],1),'n',len(z),'; '.join('%s %s %.1f/%.1f/%.1f'%s for s in z[:6]),flush=True)
if __name__=='__main__':
 a=Laderas()
 for k,r in a.urb.items():
  g=a.tramo(k);g.informe(g.p)
