from base_v import *
import fusion_o as o,formas20 as fm
def obtener():
 w=mundo()
 fg=np.asarray(w.obj['matrix'][:,9:12],float)
 out={}
 for k,it in REG.items():
  cent=np.array(it['origen']);mat=np.array(it['matrix'][:9]).reshape(3,3)
  sel=np.where(((fg[:,0]-cent[0])**2+(fg[:,2]-cent[2])**2)<50**2)[0]
  objetos=[]
  for i in sel:
   r=w.obj[i];m=r['matrix'].astype(float);local=(m[9:]-cent)@mat.T
   objetos.append({'id':int(r['ids']),'n':w.n[r['model']],'xyz':m[9:],'loc':local,'matrix':m,'i':int(i)})
  out[k]=objetos
  print(k,len(sel),[(Path(r['n']).stem,np.round(r['xyz'],2).tolist()) for r in objetos if 'barrel' in r['n']or 'bidon' in r['n']or 'drum'in r['n']][:8])
 save(RES/'alrededores.json',out)
 items={}
 for c,n in enumerate(w.n):
  if re.search('barrel|bidon|drum|waterbutt|rainwater',n):
   sel=w.obj[w.obj['model']==c];items[n]=[{'id':int(r['ids']),'matrix':r['matrix']}for r in sel]
 print({n:len(v)for n,v in items.items()if v})
 save(RES/'recipientes.json',items)
 save(RES/'catalogo.json',w.n)
 np.save(RES/'h.npy',w.h)
if __name__=='__main__':obtener()
