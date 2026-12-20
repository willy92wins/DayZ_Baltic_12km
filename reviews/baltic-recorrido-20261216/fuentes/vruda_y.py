from ribera_y import *
from ajuste_y import corregir
V1=19399459
V2=19399454
def vruda(i,T,cat):
 x,z,r,ids,_=records[1 if i==V1 else 3]
 x,z=(5337,6047)if i==V1 else(5222,5896)
 st=.16
 X,Z,s,w,t,b,l=fra(T,x,z,r,st,cat,ids)
 wet=(w>t);orig=(w>b)
 D0=edt(orig)*st;D1=edt(wet)*st;df=edt(~wet)*st
 sec=np.sin(.59*X-.56*Z)+.64*np.sin(.53*Z+.34*X)+.58*np.cos(.91*X+.32*Z)
 zeta=ga(wet.astype(float),2.02/st)
 altura=l+np.clip(((.424 if i==V1 else .371)+.023*sec-zeta)*1.6,-.87,.37)
 # Un arco convexo acompaña la salida del afluente, sin la lengüeta que terminaba en triángulo.
 if i==V1:
  frente=6046.53-2.33*fade((5339-X)/8.)-.29*np.cos(.66*X-.21*Z)
  altura=np.maximum(altura,np.minimum(l+.46,l+(frente-Z)*.25)-1.4*fade((5337-X)/2.54))
  altura=np.maximum(altura,l+.33-1.78*fade((6042-Z)/1.4)-1.7*fade((X-5345)/2.35)-1.48*fade((6046-Z)*-1.24)-1.52*fade((5343-X)/2.81))
  altura=np.maximum(altura,l+np.clip((.513-ga(wet.astype(float),3.3/st)+.014*sec)*1.69,-.85,.36)-fade((X-5333.)/3.))
 else:
  altura=np.maximum(altura,l+np.clip((.452-ga(wet.astype(float),2.98/st)+.018*sec)*1.69,-.68,.34)-.53*fade((5223-X)/4.))
 margen=1.05 if i==V1 else .74
 k=fade((X-5335)/4.)*fade((5349-X)/3) if i==V1 else 0
 altura=np.minimum(altura,l+.56-1.42*fade((D0-margen-k*.25)/.86))
 altura=np.minimum(altura,l+.58-1.45*fade((D1-margen-k*.25)/.85))
 if i==V2:
  ancho=ndi.maximum_filter(D0,int(6./st))
  altura=np.minimum(altura,l+.49-1.42*fade((D0-.195)/.62)+1.2*fade((ancho-1.95)/1.44))
  altura=np.minimum(altura,l+.49-1.25*fade((D1-.20)/.61)+1.5*fade((X-5222.)/3.))
 altura=ga(altura,.53/st)
 banda=fade((23-np.hypot(X-x,Z-z))/4)*fade((3.7-df)/2.26)*fade((3.2-D1)/1.62)
 if i==V1:
  # Cubrir la punta al pie del encuentro, con una orilla de textura y pendiente continuas.
  extra=fade((X-5341)/4.)*fade((5355-X)/4.)*fade((Z-6036)/5.5)*fade((6057-Z)/5.1)
  altura=np.maximum(altura,t+.112+.027*sec-.42*(1-extra)-.41*fade((l-.03-t)/.4))
  banda=np.maximum(banda,extra*fade((3.-df)/1.22))*fade((X-5315)/4.)
  banda*=fade((5356-X)/3.2)
 else:
  banda*=fade((X-5205)/5)*fade((Z-5889)/1.94)
  for tag in ('firme','rail'):
   obj=zonaT(tag,x,z,r+3)
   if len(obj):
    m=raster(obj,x,z,st,len(t))>-60
    if m.any():banda*=fade((edt(~m)*st-1.8)/2)
 objetivo=t-.19+banda*(np.minimum(altura,t+1.6)-t+.19)
 # El borde del nuevo modelo siempre termina dentro del terreno o de la banqueta anterior.
 top=capaY(X,Z,t,objetivo,j=3)
 print(i,len(top))
 return top
def obtener(T):
 c={}
 for title,x,z,ids in sets[:2]:
  a=sector(x,z,66)
  v=salientes(a,ids,G0,tol=.061)
  tree=cKDTree(np.vstack([q[:,::2]for i,q,d in v]))
  for i in ids:
   m,b,top=corregir(i,tree,a,T)
   c[i]=dict(gravaV=top,grava=b)
 for i in [V1,V2]:
  top=vruda(i,T,c);c[i]=dict(gravaV=top,grava=top)
 return c
rowsVR=[(x,z,r,ids+([V1]if key=='VR1'else[V2]),key) for x,z,r,ids,key in [records[1],records[3]]]
if __name__=='__main__':
 T=np.load(D/'ribazos/relieve.npy');G[:]=T
 cat=obtener(T)
 draw('vrd3Y',cat,T,rowsVR)
 for x,z,r,ids,key in rowsVR:
  print(medir(x,z,r,ids,cat,T)['vista'])
  a=sector(x,z,60)
  print(evaluar(a,sumar(a,cat,ids),ids,T)[1::2])
 draw('vrd2Y',cat,T,rowsVR)
