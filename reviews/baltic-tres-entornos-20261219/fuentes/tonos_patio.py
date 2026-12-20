"""Materiales de terreno por coordenada. Cada losa, reparación y chorreón tiene lugar propio."""
from soleras import *
from materia import color,mezcla,tono,escalon,ruido,fractal,sat,rotura,gradiente,entero,escribir
from intemperie_zinc import modul,caida
import gc
FL=np.float32
def mascara(n,h,w):
 _,_,_,(u,v),_=ZONAS[n]
 a=Image.new('L',(w,h),0)
 q=pix(n,sh.get_coordinates(trazas()[n]))-[u,v]
 ImageDraw.Draw(a).polygon(list(map(tuple,q)),255)
 return ndi.distance_transform_edt(np.asarray(a)>0).astype(FL)/ZONAS[n][1]
def ejes_uv(n,top,end):
 k,e,(x,y,X,Y),(a,b),g=ZONAS[n]
 w,h=caja(n)
 uu=(np.arange(w,dtype=FL)[None,:]+.5)/e
 vv=(np.arange(top,end,dtype=FL)[:,None]+.5)/e
 return (vv+x,uu+y)if g else (uu+x,Y-vv)
def roseta(c,h,x,y,cal,gr,agua):
 # Mosaico de teselas de 35 mm. Girasol constructivista apuntando al mural del teatro.
 u=x+4.90;v=y+20.35
 an=np.arctan2(v,u);d=np.hypot(u,v)
 s=abs((an+pi/12)%(pi/6)-pi/12)
 rx=np.cos(np.floor((an+pi/12)/(pi/6))*pi/6)*u+np.sin(np.floor((an+pi/12)/(pi/6))*pi/6)*v
 petalos=(s<np.minimum(.261,1.08*(1.015-d)))&(d>.274)&(rx>.28)
 cardenillo=mezcla(color([59,87,86]),color([82,101,93]),sat(.34*cal+.52))
 base=mezcla(color([160,150,124]),cardenillo,((d<1.005)|(d>1.22))*1.)
 ala=mezcla(color([139,69,46]),color([174,121,68]),(np.sin(12*an+.18)>0)*1.)
 base=mezcla(base,ala,petalos*1.)
 base=mezcla(base,color([174,148,94]),((d<.277)|((d>1.058)&(d<1.18)))*1.)
 base=mezcla(base,color([118,57,38]),((d<.206)|((d>1.089)&(d<1.155)))*1.)
 tess=modul(d,.035)
 tes2=modul(an*(np.maximum(12,np.round(d*2*pi/.035))/(2*pi)),1.)*.035
 gap=escalon(.005,.0015,np.minimum(tess,tes2))
 man=escalon(.96,1.58,cal*.63+agua*.8+.17*gr)
 albedo=tono(base,8*np.sin(np.floor(28.57*d)*7.65+np.floor(an*d/.035)*17.9)+3.6*gr-33*gap)
 t=escalon(1.256,1.24,d+.002*gr)*(1-.91*man)
 return mezcla(c,albedo,t),h+(.66-.38*gap+.042*gr-h)*t
SUMIDEROS={'foro':[(-12.4,-20.71,.23),(.18,-21.76,.21)],'muelle':[(-9.8,-12.97,.24),(.48,-13.35,.2),(10.28,-12.47,.26)],'patio':[(3.55,11.02,.185)],'norte':[(16.72,-6,.245)],'sur':[(-16.15,-7.19,.198)]}
def campo(n):
 w,h=caja(n);s=(h,w);r=np.random.default_rng(9541+list(ZONAS).index(n)*317)
 return dict(d=mascara(n,h,w),ca=fractal(r,s,[(220,.65),(85,.50),(34,.32),(9,.19),(3,.16)]),
  agua=fractal(r,s,[(164,.49),(68,.51),(19,.24),(5,.21),(2.3,.14)]),por=ruido(r,s,2.4),
  gr=r.standard_normal(s,dtype=FL),sal=ruido(r,s,21),roto=rotura(s,int(7*w),int(w*h/48100+3),.84))
def acabado(n,top,end,b):
 x,y=ejes_uv(n,top,end)
 k=ZONAS[n][0];b={t:o[top:end]for t,o in b.items()}
 gr,ca,sal,agua,por,roto,d=(b[t]for t in ('gr','ca','sal','agua','por','roto','d'))
 alto=(n=='foro');puerto=k=='U01';obra=k=='U02'
 cx=.591 if alto else (2.766 if puerto else 1.661 if obra else .91)
 cy=.588 if alto else (1.70 if puerto else 1.254 if obra else .653)
 ux=x+4.90 if alto else x+.98;vy=y+20.35 if alto else y-.72
 i=np.floor(ux/cx);j=np.floor(vy/cy)
 gi=np.sin(i*17.611+j*23.157+i*j*21.415)
 gj=np.cos(j*11.41-i*14.622+i*j*5.7)
 dist=np.minimum(modul(ux,cx),modul(vy,cy))
 prof=escalon(.013,.001,dist+.0017*por+.0011*gr-.009*escalon(.59,1.62,ca+.17*gr))
 peg=caida(dist,.034)
 poro=escalon(.97,1.54,gr+.54*por)
 quiebre=escalon(.73,1.61,.62*agua+.26*gr+.43*sal+ca*.39+peg*.73)
 color0=([134,128,115] if alto else [119,119,112] if puerto else [105,99,90] if obra else[119,115,105])
 cc=tono(color(color0),7.8*gi+5.68*gj+6*sal+9.4*ca-6*agua)
 cc[:,:,0]+=gi*3.2;cc[:,:,2]+=gj*3.6
 mate=escalon(.14,.02,d+.023*ca)
 z=.67-.08*quiebre
 if alto:
  guarda=(abs(vy)<1.76)&(abs(vy)>1.201)&(abs(ux)<5.91)
  lado=(abs(ux)<5.90)&(abs(ux)>5.315)&(abs(vy)<1.753)
  cc=mezcla(cc,tono(color([133,83,65]),5.7*gi+7*sal+.9*gr+6*ca),.78*(guarda|lado))
  motivo=((abs(ux)<5.303)&(abs(vy)<1.16))&(((i+2*j)%5)==1)
  cc=mezcla(cc,tono(color([99,109,101]),12*gj+8*agua),.69*motivo)
  cc,z=roseta(cc,z,x,y,ca,gr,agua)
  masa=escalon(1.245,1.266,np.hypot(ux,vy)+.004*gr)
  prof*=masa;peg*=masa
 # Remiendos de dos vertidos de cemento y manchas de salitre.
 rem=escalon(.68,1.1,agua+.24*ca+.06*gr)*escalon(1.44,.05,sal+.31*por+.24*gr)*escalon(.58,2.45,roto*.6+peg*.28-gi*.25+ca*.57+.61)
 cc=mezcla(cc,tono(color([80,81,76]if puerto else[89,82,73]),9.5*ca+8*por),rem*.75)
 cuerpo=1.-rem*.79
 # Canto pintado, desgastado en los puntos de paso. En el varadero sigue al mar.
 if puerto:
  fila=escalon(.085,.052,abs(d-.238)+.014*por)*((y<-11.15)&(x>-8.9)&(x<10.85) if n=='muelle'else np.zeros_like(d))
  raya=escalon(.082,.049,abs(x-(-25.65))+.016*por)*((n=='escala')&(y<-.8)&(y>-5.06))
  marca=(fila+raya)
  cc=mezcla(cc,tono(color([195,162,79]),ca*12+sal*6),marca*escalon(-1.,.51,ca+.36*agua+.29*gr)*.81)
 if obra:
  banda=(abs(y+.20)<1.664)&(abs(x)>17.36)&(abs(x)<17.65)&(n in ('sur','norte'))
  marca=(d>.09)&(d<.22)&((y<-9.61)&(n in ('lote','planchas')))
  barniz=escalon(-.34,.42,ca*.38+.49*agua+.18*gr+.11*por)
  cc=mezcla(cc,tono(color([190,150,55]),ca*13+sal*4),barniz*.72*(marca|banda))
 # Tapas de fundición con marco, ranuras y dos orificios. Evitar otras capas sobre el pavimento.
 hierro=0.;chorro=0.
 for px,py,ancho in SUMIDEROS.get(n,[]):
  a=x-px;t=y-py
  tapa=np.maximum(abs(t),abs(a))-ancho
  caja=escalon(.016,-.009,tapa)
  tornillo=np.hypot(abs(a)-ancho+.025,abs(t)-ancho+.025)
  ran=escalon(.013,.004,modul(a,.046))*escalon(-.034,-.062,tapa)*(abs(t)>.018)
  ran=np.maximum(ran,escalon(.016,.006,tornillo))
  cc=mezcla(cc,tono(color([62,56,48]),-39*ran+sal*9+ca*6+13*caida(tapa+.027,.009)),caja)
  z=z+(.64-.77*ran-z)*caja
  hierro=np.maximum(hierro,caja)
  chorro=np.maximum(chorro,escalon(.87,.175,np.hypot(a-.044*ca,(t+.13+.04*agua)*.665)+por*.046+gr*.03))
 op=caida(d,.32)
 junta=(.58*prof+.15*peg)*cuerpo*(1-hierro)
 poros=(gr*5.94+por*6.05+poro*5)
 cc=tono(cc,poros-50.*junta-21*op-28*roto-32*chorro-12*quiebre-18*mate)
 z=z-.98*junta+.099*gr+.094*por-.15*poro-.46*roto-.12*quiebre-.15*mate
 humedo=sat(.22*op+.33*chorro+.52*escalon(.21,1.7,agua+ca*.35+.13*gr))
 liquen=escalon(.23,1.03,agua*.69-gi*.26+sal*.4+.2*por+.25*gr)*sat(junta+op*.77+mate+.28*chorro)
 cc=mezcla(cc,tono(color([57,65,41]),gr*7.7+ca*4.9+por*6.8),liquen*.81)
 cc=mezcla(cc,tono(color([88,77,57]),gr*10+sal*6+por*7),sat(op*escalon(-.8,.89,ca+.4*agua+.159*por+.26*gr))*.81)
 cc=tono(cc,-19.*humedo+6.*escalon(1.23,1.72,sal+agua-.21*gr) )
 # Gravilla y corteza en los pies del tablón. El granito de Begunitsy lleva motas de cuarzo.
 chis=escalon(1.44,2.74,.81*por+.53*gr)
 cc=tono(cc,chis*22)
 if obra:
  restos=chis*sat(op+.45*ca-.32*sal+.38)
  cc=mezcla(cc,tono(color([162,125,72]),17*gr),.74*restos)
 return entero(cc),z,.81-.57*humedo-.24*hierro,sat(.035+.038*humedo+.135*hierro)*255
def losas(dst):
 d=4096
 c=np.empty((d,d,3),'B');c[:]=[99,93,85]
 h=np.full((d,d),.48,FL);r=np.full((d,d),.76,FL);sp=np.full((d,d),8,FL)
 for n in trazas():
  W,H=caja(n);a,y=ZONAS[n][3]
  print('Paño',n,W,H,flush=True)
  b=campo(n)
  for top in range(0,H,160):
   end=min(top+160,H)
   for arr,v in zip((c,h,r,sp),acabado(n,top,end,b)):arr[y+top:y+end,a:a+W]=v
  for arr in (c,h,r,sp):
   # Sacar el borde ocho píxeles para las mipmaps.
   arr[y:y+H,a-8:a]=arr[y:y+H,a:a+1]
   arr[y:y+H,a+W:a+W+8]=arr[y:y+H,a+W-1:a+W]
   arr[y-8:y,a-8:a+W+8]=arr[y:y+1,a-8:a+W+8]
   arr[y+H:y+H+8,a-8:a+W+8]=arr[y+H-1:y+H,a-8:a+W+8]
  del b
  gc.collect()
 escribir(dst,'baldosa',c,h,r,sp,1.23)
if __name__=='__main__':
 dst=Z/sys.argv[1]/'texturas';dst.mkdir(parents=True,exist_ok=True)
 losas(dst)
