from entradas import *
def prueba(base):
 acc=Accesos(base,'hu')
 datos=read(D/'lotes3.json');salidas=read(base/'entradas.json')
 ejes0=read(base/'lineas.json')
 fotos=[]
 for s in datos:
  if s['id']not in salidas or salidas[s['id']]is not None:continue
  p=np.array(s['p']);i,j=grid(*p);n=360;j=max(n+1,min(6140-n,j));i=max(n+1,min(6140-n,i));g=np.s_[i-n:i+n,j-n:j+n]
  a=np.zeros((n*2,n*2,3),'B');a[:]=[139,150,108]
  f=acc.reserva[(i-n+np.arange(2*n)[:,None]+1)//3,(j-n+np.arange(2*n)+1)//3]
  a[f]=[113,95,54];a[acc.agua[g]]=[68,127,162];a[acc.via[g]]=[65,56,48]
  a[mascara2()['vial'][g]]=[225,182,117];a[acc.red[g]>0]=[255,248,213]
  im=Image.fromarray(a);d=ImageDraw.Draw(im)
  def xy(q):return np.array(q)*[.5,-.5]+[n-j,6141+n-i]
  def punto(p,r,c,outline='black'):
   x,z=xy(p);d.ellipse((x-r,z-r,x+r,z+r),fill=c,outline=outline,width=1)
  for b in acc.piedra:
   if leng(b-p)<950:punto(b,6,'#89fe9f')
  for station in ejes0['estaciones']:
   if leng(np.array(station['p'])-p)<850:punto(station['p'],7,'#77affd')
  for l in [s]+s['variantes']:
   c=np.array(l['p']);punto(c,5,'#ffb300'if s!=l else '#f64a23')
   print(s['nombre'],c,acc.canto.query(c)[0],l['clase'],l['revisar'],flush=True)
   if s!=l:
    res=acc.salida(c,930)
    if res:
     print('OK',res['metros'],res['pies'],res['pendiente'],flush=True)
     d.line(xy(res['p']).ravel().tolist(),fill='#ff803c',width=3)
  fotos.append(im)
 combined=Image.new('RGB',(len(fotos)*512,512)); 
 for j,p in enumerate(fotos):combined.paste(p.resize((512,512),Image.Resampling.LANCZOS),(512*j,0))
 combined.save(D/'entrar.png')
if __name__=='__main__':prueba(D/'B1')
