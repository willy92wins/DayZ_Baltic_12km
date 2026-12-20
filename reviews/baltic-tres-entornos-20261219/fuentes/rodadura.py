"""Huellas superficiales discontinuas, ajustadas a la línea del camión, sin volumen ni plano de apoyo."""
from tonos_patio import *
def rodadas(dst):
 W,H=2048,1024
 s=(H,W)
 X,Y,A,B=CAMBIO
 r=np.random.default_rng(74471)
 x,y=np.meshgrid(X+(np.arange(W,dtype=FL)+.5)*(A-X)/W,B-(np.arange(H,dtype=FL)+.5)*(B-Y)/H)
 t=trazado_camion()
 l=np.linspace(0,t.length,int(t.length*64))
 points=sh.get_coordinates(sh.line_interpolate_point(t,l))
 dl=np.gradient(points,axis=0);dl/=np.linalg.norm(dl,axis=1)[:,None]
 ar=cKDTree(points);pos=np.stack((x,y),axis=2)
 d,i=ar.query(pos,workers=2)
 diff=pos-points[i];tg=dl[i]
 ab=(tg*diff).sum(2)
 a=(tg[:,:,0]*diff[:,:,1]-tg[:,:,1]*diff[:,:,0]).astype(FL)
 b=(l[i]+ab).astype(FL)
 del tg,diff,dl,pos,d,i
 sal=fractal(r,s,[(110,.647),(57,.471),(22,.37),(8,.267),(4,.198)])
 n=fractal(r,s,[(32,.55),(11,.43),(4,.33),(2.3,.27)])
 v=ruido(r,s,2.2);grain=r.standard_normal(s,dtype=FL)
 lodo=fractal(r,s,[(164,.53),(71,.52),(37,.38),(12,.25)])
 # Pares de neumáticos por cada eje, con dos pasadas de distinta apertura y curva interior.
 cerca=a*0.;labio=a*0.;dibujo=a*0.;apoyo=a*0.
 des=.077*sal+.056*n+.017*v+.024*grain
 for j,offset in enumerate([0.,.39,-.242]):
  for lado in (-1,1):
   trayectoria=offset+.087*sin(.81*j)+.048*np.cos(.91*b+j)+.064*np.cos(.37*b-2*j)
   carril=trayectoria+lado*(.938-.046*j+.021*np.sin(1.15*b))
   u=a-carril+.16*des
   d=abs(u)
   rod=escalon(.28,.11,d+des*.61)
   peso=1. if j==0 else .45*escalon(-1.22,1.81,lodo+.66*sal-.74*n+j*.31)
   cerca=np.maximum(cerca,rod*peso)
   labio=np.maximum(labio,caida(abs(d-.263+.26*des),.069)*peso)
   paso=modul(b-.84*abs(u)+j*2.345+.009*n,.198+.003*j)
   taco=escalon(.067,.029,paso+.006*grain)*escalon(.203,.136,d)*escalon(.013,.036,d)
   dibujo=np.maximum(dibujo,taco*peso)
   apoyo=np.maximum(apoyo,escalon(.55,.29,d+des)*peso)
 desg=escalon(.013,.92,(lodo*.29+sal*.4+.97)+grain*.23)
 lugar=escalon(2.07,1.34,abs(a)+des)*escalon(t.length+1.23,t.length-3.,b+des)
 lugar*=escalon(Y+.54,Y+4.,y+.31*sal+.076*grain)*escalon(B-.12,B-.63,y+.01*n)
 # Borde de grava muy roto para enlazar con el terreno base. Altura de la capa puramente óptica.
 humedad=escalon(-.1,1.4,lodo+.42*n+.25*sal)
 alfa=sat((apoyo*.64+cerca*.74+labio*.86+.27*escalon(-.03,1.1,n+sal))*desg)*lugar
 tela=entero((alfa>r.uniform(.12,.95,s))*255)
 tono0=tono(color([91.,80.,65.]),9.6*sal+7.5*n+6.6*grain+7.8*v)
 tono0=tono(tono0,13*labio-cerca*(13.+9*humedad)-14*dibujo*escalon(-.84,.85,n+.67*lodo)+5*escalon(.75,1.95,v))
 man=escalon(.82,1.24,2.73*grain+v+n-4.1)
 cc=mezcla(tono0,tono(color([127.,116.,92.]),8.35*n),man*.687)
 cc=mezcla(cc,tono(color([65.,58.,50.]),6*grain+12*v),sat(humedad*cerca*.47))
 pix=np.concatenate((entero(cc),tela[:,:,None]),2)
 assert not(tela[0].any()or tela[-1].any()or tela[:,0].any()or tela[:,-1].any())
 assert .045<(tela>0).mean()<.29
 Image.fromarray(pix).save(dst/'rodera_ca.png',compress_level=2)
 print('Rodadura',t.length,round((tela>0).mean(),3),np.mean(pix[tela>0],axis=0))
if __name__=='__main__':
 dst=Z/sys.argv[1]/'texturas';dst.mkdir(parents=True,exist_ok=True)
 rodadas(dst)
