from aluvion import *
from dibujo_sur import entorno,revision,calcular,generar,lamina_terreno,leer_modelo,caras_t
from respaldo_temporal import real
def tono(mat,k):
 if k==s13:return mat
 def cambio(b,n):
  assert mat.count(b)==1
  return mat.replace(b,n)
 mat=cambio(b'1.031,1.114,1.024',b'1.071,1.153,1.047')
 mat=cambio(b'1.07,1.155,1.075',b'1.121,1.204,1.113')
 return mat
def tierras(mm,stats,t,v,r,k):
 n=512;w=96.;o=Curso(k);cx,cz=centro(o)
 xx,zz=np.meshgrid(cx+(np.arange(n)+.5-.5*n)*(w/n),cz-(np.arange(n)+.5-.5*n)*(w/n))
 q=np.c_[xx.ravel(),zz.ravel()]
 def medir(tris):
  pl=Plano(tris)
  return np.hstack([pl.top(b)for b in np.array_split(q,6)]).reshape(xx.shape)
 g=suelo(q,t).reshape(xx.shape);rio=medir(v);gr=medir(r)
 a=np.memmap(real/'piel8/m0.dxt','B','r',shape=(3072,3072,16))
 cells=np.zeros((n,n,3),'f')
 for j in np.unique((12288-zz).astype(int)//384):
  for i in np.unique(xx.astype(int)//384):
   roi=(((12288-zz)//384)==j)&((xx//384)==i)
   b=np.array(dds(a[96*j:96*(j+1),96*i:96*(i+1)].tobytes(),384,384,0xff05))
   cells[roi]=b[np.floor(12288-zz[roi]).astype(int)%384,np.floor(xx[roi]).astype(int)%384,:3]/255.
 bosque,hoja,alto=ndi.gaussian_filter(cells,(2.9,2.9,0.)).transpose(2,0,1)
 fuera=gr<g
 # Mezclar antes del contacto incluso si la altura del relleno cambia deprisa. Variar la anchura según las curvas.
 pie=ndi.distance_transform_edt(~fuera)*(w/n)
 tierra=ndi.distance_transform_edt(np.maximum(g,gr)>=rio)*(w/n)
 dif=gr-g
 rng=np.random.default_rng(31236 if k==s13 else 46014)
 def bloque(l):
  a=ndi.gaussian_filter(rng.normal(size=xx.shape),l*n/w)
  return a/a.std()
 a= bloque(1.33);b=bloque(.63);c=bloque(.215);d=bloque(.11)
 grano=.43*a+.29*b+.18*c+.10*d
 linde=np.maximum(1.-mix(pie+.34*grano,.24,1.78),1.-mix(dif,.025,.273))
 agua=mix(tierra+.16*grano,.12,.87)
 manchas=mix(.55*a+.4*c-.26*b+.35*d,-.67,1.14)*mix(tierra,.31,1.51)
 toca=agua*np.clip(.9*linde+.41*manchas,0.,.976)
 # El tono del talud se hereda de la textura de suelo definitiva sin formar una banda monocolor.
 # Donde la superficie circundante es grava se usa el árido claro. En el pinar se prolonga la hojarasca.
 granos=np.maximum(0.,1.-bosque-hoja-alto)
 fango=(.135+.26*manchas)*granos
 conif=np.minimum(1.,(.97+.13*grano)*bosque+.092*manchas)
 hierba=(hoja+alto)*np.maximum(0.,.78+.12*grano)+.075*manchas
 mat=np.stack((fango,conif,hierba),-1)
 rgb=toca[:,:,None]*mat+(1.-toca[:,:,None])*mm.astype(float)/255.
 rgb=ndi.gaussian_filter(np.maximum(0.,rgb),(.67,.67,0.));rgb/=np.maximum(1.,rgb.sum(-1,keepdims=True))
 out=np.uint8(np.rint(rgb*255.))
 mask=(dif>=0.)&(tierra>0.)&(tierra<4.)
 stats.update(primera_mezcla=stats['despues'],despues=out[mask].mean(0),banda_m2=np.sum(mask&toca.astype(bool))*(w/n)**2,entrada=read(real/'piel8/areas.json')['sha']['m0.dxt'])
 return out,stats
def realizar(root):
 tabla={};art={};medir={}
 for k in (s13,s14):
  o,t,v,a,r=calculo(k);g=afinar(o,t,r)
  medir[k]=comparar_corte(o,t,r,g)
  tabla[k]=o,t,v,a,g
  art[k]=empaquetar_mask(root,k,t,v,g,tierras,tono)
  save(root/(k+'-mezcla.json'),art[k])
 save(root/'texturas.json',dict(archivos={a:g for f in art.values()for a,g in f['archivos'].items()},mascaras=art))
 save(root/'rebaje.json',medir)
 producir(root,lambda k,c:tabla[k])
def terminar(raiz,sol,tag):
 root=D/tag;root.mkdir(exist_ok=True)
 base=D/raiz
 for k in (s13,s14):
  calcular(D/sol,k,.00799,crudo=raiz)
 for n in ('altura_prueba.npy','wrp.json','control_terreno.json'):
  f=D/'cauces3'/n
  if not (root/n).exists():os.link(f,root/n)
  assert (root/n).samefile(f)
 if not (root/'native.log').exists():generar(raiz,tag,sol)
 if not (root/'obra.json').exists():revision(tag,raiz,sol)
 if not (root/'control_cauces.json').exists():entorno(root)
 if not (root/'dibujo.npz').exists():lamina_terreno(root)
 for p in (D/sol).glob('*.npz'):put(root/'agrupaciones'/p.name,p.read_bytes())
 put(root/'rebaje.json',(base/'rebaje.json').read_bytes())
 revisar(root)
def revisar(root):
 prev=D/'cauces4'
 obj=read(root/'obra.json')['objetos'];orig=read(prev/'obra.json')['objetos']
 check={}
 for n,r in obj.items():
  b=(root/'native/output'/n).read_bytes();a=(prev/'native/output'/n).read_bytes()
  assert code(b)==r['actual']and code(a)==orig[n]['actual']
  m,p=leer_modelo(b);m0,p0=leer_modelo(a)
  assert r['ruta']==orig[n]['ruta'] and r['origen']==orig[n]['origen']
  def clave(mm,pp,j,t):
   return Counter(tuple(tuple(x)for x in tr)for tr in caras_t(mm.lods[j],pp[j],t))
  for j,tx in [(0,flow),(3,contacto_agua)]:
   assert clave(m,p,j,tx)==clave(m0,p0,j,tx)
   assert r['agua']==sum(clave(m,p,j,tx).values())
  assert r['grava']==orig[n]['grava']
  assert r.get('caras_tablero')==orig[n].get('caras_tablero')
  check[n]=dict(anterior=code(a),nuevo=code(b),agua=r['agua'],tablero=r.get('caras_tablero'),grava=r['grava'])
 nuevo=read(root/'control_cauces.json');antes=read(prev/'control_cauces.json')
 for k in (s13,s14):
  for f in ('visible','contacto','altura','agua_pie','anclaje','error_tablero','juntas','margen_lateral','tablero_agua'):
   if f in antes[k]:assert nuevo[k][f]==antes[k][f],(k,f,nuevo[k][f],antes[k][f])
 save(root/'uniformidad.json',dict(entrada=prev.name,igual=['superficie de agua','contacto de agua','tablero','apoyos','juntas'],modelos=check))
 print('Releídos',len(check),'modelos. Agua, tablero y apoyos coincidentes',flush=True)
if __name__=='__main__':
 raiz,sol,tag=sys.argv[1:]
 if not(D/raiz/'native.log').exists():realizar(D/raiz)
 terminar(raiz,sol,tag)
