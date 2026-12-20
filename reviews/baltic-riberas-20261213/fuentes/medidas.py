from cartografia import *
from comprobar import revisar
def aristas():
 out={}
 for i,(x,z,r) in {1:(2041,5273,53),2:(8151,11291,64)}.items():
  def contorno(db,grid):
   p=components(evaluar(db,grid,(x,z,r+14)))[0]
   # Sample the boundary at a fixed 6 m chord on each side, excluding clipping borders.
   ring=p.exterior
   s=np.arange(0.,ring.length,.5)
   def coords(d):return sh.get_coordinates(sh.line_interpolate_point(ring,(s+d)%ring.length))
   a,q,b=[coords(j) for j in [-6.,0.,6.]]
   ok=(np.abs(q-[x,z]).max(axis=1)<=r)
   def unit(arr):return arr/np.maximum(np.linalg.norm(arr,axis=1)[:,None],1.e-7)
   turn=np.degrees(np.arccos(np.clip(np.einsum('ij,ij->i',unit(q-a),unit(b-q)),-1,1)))[ok]
   return dict(muestras=len(turn),p90=round(float(np.percentile(turn,90)),2),media=round(float(turn.mean()),2),sobre60=round(100*float((turn>60).mean()),2))
  out[str(i)]=dict(ventana=[x,z,r],antes=contorno(Visual('vista'),g0),ahora=contorno(compiled()[1],g))
 print(out)
 save(U/'aristas.json',out)
if __name__=='__main__':
 revisar()
 perfiles(g)
 save(U/'bordes.json',validacion(g))
 aristas()
 import cartografia as car
 car.uniones=read(U/'uniones.json')
 car.perfiles_n=read(U/'perfiles116.json')
 imagenes(tabla())
 r=read(U/'resumen.json');r['aristas']=read(U/'aristas.json');save(U/'resumen.json',r)
 print('final')
