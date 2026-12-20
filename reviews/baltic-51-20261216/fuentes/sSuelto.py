from sFaldon import *
def cortina(d,n,caps=None):
 X,Z,W,G,J,U,T,wet,real,step,lv,sd,F=estado(d)
 B=mas(d,base_m(n)if caps is None else caps)
 if n=='SA':B=np.full_like(G,-90.)
 H=np.maximum(G,B)
 R=np.maximum(J,B)
 mojad=W>H+.008
 activo=U>R+.008
 area=focos(n,X,Z)
 gap=edt(~mojad)*step
 m=edt(mojad)*step
 inside=edt(activo)*step
 dist=m-gap-np.where(mojad,1.,-1.)*step*.5
 def sm(a,b):return blur(a,b/step)
 # La curva de contacto guía el borde, sin copiar el dibujo en celdas del satélite.
 noise=.53*np.cos(.722*X-.912*Z)+.31*np.sin(1.02*X+.666*Z)+.16*np.cos(1.73*X-1.42*Z)
 small=.29*np.sin(X*1.23+Z*2.236)+.42*np.sin(X*2.97-Z*1.74)+.26*np.cos(3.21*X+Z*3.1)
 d0=sm(dist,.15)
 d1=sm(dist,.663)
 d1=d1/np.maximum(np.hypot(*np.gradient(d1,step)),.616)
 arc=(d1*.62+d0*.38)-.044+.022*noise
 # No estrechar el canal continuo. Fijar la cota sólo en el borde y la playa inmediata.
 arch=sm(lv,.168)-.218*arc
 arch=np.minimum(arch,sm(lv,.168)+.098)
 arch=np.minimum(arch,lv+.13*(1.-fade((m-.202)/.29))-.075*fade((m-.202)/.29))
 near=sm(fade((inside-.344)/.336),.118)
 arch=np.minimum(arch,lv+.121-.213*near)
 pad=1.-fade((gap-.23)/(.41+.07*noise))
 arch=F-.077+(np.maximum(arch,F-.077)-F+.077)*pad
 if n=='TI':
  # Suavizar las dos inflexiones de la misma orilla con una sola tangente.
  a=X-11280.;b=Z-6562.
  target=6562.623+.117*np.cos((a+2.01)*.804)
  yy=1.45+.224*(target-Z)
  rad=np.hypot((a-.2)/3.17,(b-.48)/1.22)
  w=1.-fade((rad-.74)/.51)
  arch=np.maximum(arch,F-.075+np.maximum(0.,yy-F+.075)*w)
 if n=='SA':
  a=X-5974.91;b=Z-4486.672+.045*a
  r=np.hypot(np.maximum(a,0.)/1.591,b/1.544)
  yy=sm(lv,.205)+.22*np.tanh(1.34*(r-1.029))
  w=fade((a+1.32)/1.44)*(1.-fade((r-1.67)/.94))
  arch=F-.077+np.maximum(0.,yy-F+.077)*w
 if n=='TCD':
  # Prolongar el pie del talud con una única tangente.
  a=X-11299.16
  zfit=6582.829+.327*a*a+.023*np.minimum(a,0.)**4
  delta=zfit-Z
  yy=sm(lv,.216)+.156*np.tanh(delta/1.02)
  w=fade((X-11296.49)/.72)*(1.-fade((X-11300.63)/.87))*fade((Z-6580.59)/1.18)*(1.-fade((Z-6584.03)/1.49))
  arch=np.maximum(arch,F-.065+np.maximum(0.,yy-F+.065)*w)
 # Transición irregular y más tendida en las costuras de material a vista del jugador.
 mk=sm(((H-T>.009)&~mojad).astype(float),.493)
 extension=fade((mk-.016)/.22)
 active=np.maximum(extension,1.-fade((gap-.296)/(.94+.17*noise)))
 top=sm(np.maximum(H,arch),.289)
 shoulder=np.maximum(top-.022,sm(np.maximum(H,arch),.60)-.044)
 land=shoulder+.038+.023*noise+.018*small
 land=np.minimum(np.maximum(land,H+.034+small*.009),H+.134)
 land=np.maximum(F-.068,F-.068+(land-F+.068)*fade((gap-.039)/.46)*active)
 k=area
 # Una lengüeta ya suavizada mantiene el mismo radio si la banda de textura acaba antes.
 t=B-F
 dist1=sm(fade((t+.004)/.037),.09)
 base=np.maximum(B,F-.076)
 base=np.maximum(F-.077+(H-F+.077)*dist1,base)
 val=np.maximum(arch,land)
 finish=np.maximum(F-.077,base+(np.maximum(val,base)-base)*k)
 # Recortar totalmente por debajo del relieve el contorno auxiliar.
 rim=np.maximum(abs(X-d['centro'][0]),abs(Z-d['centro'][1]))
 return F-.084+(finish-F+.084)*fade((d['L']/2.-rim-.53)/.92)
def construir(n,path,func=cortina,step=.115):
 d=antes(n,step)
 h=func(d,n)
 t=simplificaP(d,h)
 gu=d['guard'];sh.prepare(gu);cross=sh.intersects(gu,sh.polygons(t[:,:,::2]))
 if np.any(cross):
  print(n,'guard',int(cross.sum()))
  t=t[~cross]
 comprobar(n,t,.048)
 path.mkdir(exist_ok=True,parents=True)
 file=path/(n+'.npy')
 if not file.exists():np.save(file,t)
 assert np.array_equal(np.load(file),t)
if __name__=='__main__':
 cambios()
 for n in sys.argv[2:]or focus:construir(n,S/sys.argv[1])
