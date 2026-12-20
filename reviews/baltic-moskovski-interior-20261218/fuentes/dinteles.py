"""Control del intradós desde el espacio de juego sobre los ODOL antes y después."""
from paso import *
import shapely as shap
def comprobar(which):
 archivo=T/which/'native/output/baltic_moskovski_m01.p3d'
 assert sha(archivo)==read(T/which/'odol.json')['odol']
 obj=od.ODOL.from_bytes(archivo.read_bytes(),strict=True)
 # Huecos libres leídos en la fachada por sus jambas. Se evalúa la luz total
 # del hueco, incluyendo la parte que queda empotrada tras la carpintería.
 c=[('oeste',3.214,-18.50,3.55,-18.14,6.05),('galeria',3.22,-6.20,2.712,-5.807,5.226)]
 for x in (-16.544,-13.748,-10.952,-8.156):
  for lado,y in (('plaza_sur',-5.87),('plaza_norte',6.14)):
   c.append((lado+'_'+str(x),3.973,x-.701,y,x+.701,y+.36))
 for y in (1.69,-1.295,-4.28):c.append(('plaza_oeste_'+str(y),3.973,-18.5,y-.701,-18.14,y+.701))
 test={}
 for n in (1,2,3):
  l=nearlod(obj,n);p=localp(l)
  nor=np.array([r3(k)for k in l.normals])
  polys=defaultdict(list);piso=0;cielo=0
  for sec in l.sections:
   if sec.special&0x100:continue
   mat=Path(l.materials[sec.material_index].material_name).stem
   for j in sec.get_face_indices(l.faces):
    iv=list(l.faces[j].vertex_indices)
    u=p[iv]
    h=round(float(u[0,2]),3)
    if h not in (.075,5.733,3.973,3.214,3.22) or np.any(abs(u[:,2]-h)>.0001):continue
    # En el orden del ODOL en ejes locales, la cara vista desde abajo tiene
    # el mismo signo que los casetones y el opuesto al pavimento. Comprobar
    # las dos superficies reales sin importar el generador de la fachada.
    area=np.cross(u[1]-u[0],u[2]-u[0])[2]
    if h in (.075,5.733):
     if mat=='dameros' and h==.075:
      assert area<0 and max(nor[iv,1])<-.99
      piso+=1
     if mat=='oficio'and h==5.733:
      assert area>0 and min(nor[iv,1])>.99
      cielo+=1
     continue
    if area<=0:continue
    assert min(nor[iv,1])>.99
    polys[h].append(shap.Polygon(u[:,:2]))
  assert piso>=2 and cielo>=4,(n,piso,cielo)
  planos={h:shap.union_all(pp)for h,pp in polys.items()}
  nivel={}
  for k,h,x,y,X,Y in c:
   r=shap.box(x+.00025,y+.00025,X-.00025,Y-.00025)
   nivel[k]=round(float(r.difference(planos[h]).area if h in planos else r.area),6)
  test[n]=nivel
 return dict(modelo=sha(archivo),area_sin_intrados_m2=test)
def validar(antes,nuevo,fin):
 a,b=comprobar(antes),comprobar(nuevo)
 for l in (1,2,3):
  errores=list(a['area_sin_intrados_m2'][l].values());nuevos=list(b['area_sin_intrados_m2'][l].values())
  print(l,len(errores),min(errores),max(nuevos),flush=True)
  assert len(errores)==len(nuevos)==13 and min(errores)>.40 and max(nuevos)==0,(l,b)
 save(T/fin/'dinteles.json',dict(antes=a,despues=b,tolerancia_perimetro_mm=.25,alcance='11 ventanas y dos pasos rectos en los niveles de uso. Superficie sin revestir dentro del espesor del muro, sin descontar marcos.'))
if __name__=='__main__':validar(*sys.argv[1:])
