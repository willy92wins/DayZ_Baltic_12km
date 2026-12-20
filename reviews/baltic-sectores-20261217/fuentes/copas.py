from flora import *
from distribucion import tabla as escribe
import base64
grupos=['conifera','frondosa','matorral','carrizo','tronco']
def bosque(root):
 r=read(root/'wrp.json');fd=root/'baltic_trial.wrp'
 assert sha(fd)==r['wrp']
 a=np.memmap(fd,dtype=vv.DTYPE,mode='r',offset=r['offset'],shape=(r['objetos'],))
 assert len(sel)==2560580 and np.array_equal(a['model'][sel],mi)
 # Releer cada transformación de la versión final. El centro de cada ODOL permite localizar su pie en el WRP.
 v=a['matrix'][sel].astype(float)
 x=v[:,9:]-np.einsum('ij,ijk->ik',centros[mi],v[:,:9].reshape(-1,3,3))
 ids=np.full(len(ns),-1,'i')
 for k,n in enumerate(grupos):ids[especie==n]=k
 gg=ids[mi];assert min(gg)==0 and max(gg)==4
 copa=catarr('copa')[mi]*np.linalg.norm(v[:,:3],axis=1)
 radio=np.rint(np.clip(copa,.25,7.75)*4.).astype('i')
 # Coordenadas locales a 25 cm y símbolo por taxón. Sin desplegar dos millones de objetos de JS.
 q=x[:,::2];dentro=np.all((q>=0.)&(q<12288),axis=1)
 a0=np.floor(q[dentro]*4).astype('i')
 k=a0[:,0]//256+(a0[:,1]//256)*192
 u=np.argsort(k,kind='stable')
 tab=np.column_stack([a0%256,gg[dentro]*32+radio[dentro]]).astype('uint8')[u]
 off=np.r_[0,np.cumsum(np.bincount(k,minlength=192**2))].astype('<u4')
 assert len(off)==192*192+1
 bloques=np.repeat(np.arange(192**2),np.diff(off))
 re=(np.column_stack([bloques%192,bloques//192])*256+tab[:,:2]+.5)/4
 err=np.linalg.norm(re-q[dentro][u],axis=1)
 assert err.max()<.177 and np.array_equal(tab[:,2]//32,gg[dentro][u])
 def b64(a):return base64.b64encode(a.tobytes()).decode()
 # Radio de lectura para las tres posiciones. El censo es de árboles y objetos, no equivale a talas necesarias.
 arbol=cKDTree(q)
 rows=[]
 for reg0 in read(root/'reparto4.json'):
  for letra,v0 in zip('ABC',[reg0,*reg0['variantes']]):
   idx=arbol.query_ball_point(v0['p'],30.)
   nums=np.bincount(gg[idx],minlength=5)
   rows.append(dict(id=reg0['id'],nombre=reg0['nombre'],opcion=letra,sector=v0['sector'],x=v0['p'][0],z=v0['p'][1],radio_m=30,**{n:int(t)for n,t in zip(grupos,nums)}))
 assert len(rows)==222
 escribe(root/'plano/08-Entorno.csv',rows)
 datos=dict(grupos=grupos,orden='Ejes X,Z. Cuadrados de 64 m, 192 por fila desde el SO. Desplazamientos uint32 LE a ternas de bytes X/0,25 y Z/0,25 más grupo × 32 y radio de copa de referencia en cuartos de metro saturado en 31.',rejilla=b64(off),plantas=b64(tab),suma=len(tab),borde=len(q)-len(tab),error_m=err.max(),censo={a['id']+a['opcion']:[a[k]for k in grupos]for a in rows})
 save(root/'copas.json',datos)
 print(datos['suma'],datos['borde'],datos['error_m'],len(rows),flush=True)
if __name__=='__main__':bosque(D/sys.argv[1])
