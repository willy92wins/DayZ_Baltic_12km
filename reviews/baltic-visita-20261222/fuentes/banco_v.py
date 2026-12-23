from accesos_v import *
def apoyo_vise():
 k='KR01';p={}
 for name,m,pos,R in hijos(modelo_k(k).lods[0]):
  key=name.split('#')[0]
  if key in ['workbench_dz','vise']:
   l=m.lods[0];v=engine(puntos(m,l)@R+pos);p[key]=(v,v[idx(l)])
 v,q=p['vise'];sup,s=p['workbench_dz']
 z=sup[:,2].max()
 a=sup[abs(sup[:,2]-z)<.0006];frente=a[:,1].min()
 # Recortar cada triángulo en el plano situado medio milímetro bajo el tablero.
 corte=z-.0005
 def lados(a,b):
  i=(a[:,2]<corte)!=(b[:,2]<corte)
  a=a[i];b=b[i];t=(corte-a[:,2])/(b[:,2]-a[:,2])
  return a+(b-a)*t[:,None]
 rest=np.vstack([v[v[:,2]<corte]]+[lados(q[:,j],q[:,j-1])for j in range(3)])
 base=v[(v[:,1]>frente)&(abs(v[:,2]-z)<=.0006)]
 placa=MultiPoint(base[:,:2]).convex_hull
 hueco=frente-rest[:,1].max()
 return dict(z=z,frente=frente,fondo_manivela=rest[:,1].max(),separacion=hueco,contactos=len(base),superficie=placa.area,apoyo=list(placa.bounds))
def paso_escala():
 k='KR01';p=parte(k,GEOM,True)
 # Medidas en planta de la salida lateral y del giro desde el último peldaño.
 tramos=[
 (0,[(-2.885,-2.36),(-4.52,-2.36),(-5.596,-2.36),(-5.596,-.748)]),
 (0,[(-4.52,-2.36),(-8.04,-2.36)]),
 (3.45,[(-5.596,4.049),(-5.596,4.81),(-7.028,4.81),(-7.028,4.049)])]
 dm=[]
 for z,pts in tramos:
  linea=eo.sh.LineString(pts);b=eo.banda(p,z+.20,z+1.85)
  dm.append(dict(plano=z,traza=pts,ancho=2*b.distance(linea)))
 return dm
