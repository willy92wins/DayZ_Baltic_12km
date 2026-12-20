"""Comprobación de las dos incidencias de la visita 09 en los datos publicados por Binarize."""
from pasos_plaza import *
from ribetes import mechones
from revestimientos import mip
from scipy.spatial import cKDTree
def plantas_en_junta(sector,con,mat):
 # Medir en la posición que quedó en el mundo y con los dos P3D de juego.
 solidos=[]
 for obj in read(sector/'registro.json'):
  if obj['uso']!='urbano':continue
  p=con/'native/output'/Path(obj['path']).name
  assert sha(p)==obj['sha']
  m=od.ODOL.from_bytes(p.read_bytes(),strict=True)
  l=nearlod(m,1)
  puntos=vs(l,np.asarray(obj['matrix']))
  for sec in l.sections:
   if not l.textures[sec.texture_index].lower().endswith('brotes_ca.paa'):continue
   for i in sec.get_face_indices(l.faces):
    q=puntos[list(l.faces[i].vertex_indices)]
    if len(q)<3:continue
    q=q[np.argsort(q[:,2])]
    if q[1,2]-q[0,2]<.0004:solidos.append(q[:2].mean(0))
 tabla=np.unique(np.array(solidos).round(5),axis=0)
 entrada=np.array(mechones())
 dist,idx=cKDTree(tabla[:,:2]).query(entrada[:,:2])
 assert len(set(idx.tolist()))==len(entrada)and dist.max()<.002
 raices=tabla[idx]
 nivel=estudiar(sector,con)[0](raices[:,:2],True)
 fondo=nivel[0]-raices[:,2]
 assert fondo.min()>0 and fondo.max()<.032
 src=(mat/'materiales/lonja_co.paa')
 assert sha(src)==read(mat/'materia.json')['paa']['lonja_co']['paa']
 img=mip(src.read_bytes())[0][:,:,:3].astype(float)
 def brillo(x,y):
  panel='calle'if x<-17.5 else 'fondo'if y>6.1 else 'costado'if y>-5.84 else 'lonja'
  u,v=papelUV(panel,x,y)
  i,j=int(u),int(v)
  return float(img[j-1:j+2,i-1:i+2].mean())
 base=np.array([brillo(x,y)for x,y,_ in raices])
 vecinos=np.array([[brillo(x+.124*math.cos(phi),y+.124*math.sin(phi))for phi in np.arange(12)*pi/6]for x,y,_ in raices])
 limite=np.median(vecinos,axis=1)
 en_senda=raices[(raices[:,0]<-21)&(raices[:,1]<-16)]
 via=planta()['ronda']
 assert len(en_senda)
 distancia=sh.distance(via,sh.points(en_senda[:,:2]))
 assert min(distancia)>.434
 dato=dict(archivo=sha(src),raices=len(base),centro_a_centro_mm=dist.max()*1e3,raiz_bajo_piso_mm=[fondo.min()*1000,fondo.max()*1000],
  quiosco=len(en_senda),quiosco_espacio_al_centro_m=distancia.min(),tono_raiz=np.median(base),tono_alrededor=np.median(limite),
  en_junta_oscura=int(np.count_nonzero(base<limite)),curva=read(E/'curva.json'))
 print({k:v for k,v in dato.items()if k not in ('curva','archivo')})
 assert np.median(base)<np.median(limite)*.85
 save(sector/'contacto_verde.json',dato)
if __name__=='__main__':plantas_en_junta(*(Z/k for k in sys.argv[1:]))
