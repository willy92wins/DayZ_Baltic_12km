from control_s import *
def medir(u,v):
 poner()
 _,_,_,_,agua,_,_=plan()
 linea=agua[:,:,::2]
 eje=linea.mean(1)
 # Mismas coordenadas para comparar las alturas a ambos lados de la curva.
 a=np.linalg.norm(eje-[11450.85,6820],axis=1)<14
 n=normal((linea-eje[:,None]).reshape(-1,2))
 q=linea.reshape(-1,2)[:,None]+n[:,None]*np.linspace(0,1.8,46)[None,:,None]
 q=q[np.repeat(a,2)].reshape(-1,2)
 res={}
 for folder in (u,v):
  cat=read(D/folder/'grupo.json')
  obs=[objnew(i,cat[str(i)]) for i in vat]
  nivel=multi(obs,'vista')[:,:,1]
  assert abs(nivel-1.69921875).max()<.0001
  top=np.maximum(lamina(multi(obs,'gravaV'),q),suelo1(q))
  cresta=top.reshape(-1,46).max(1)-1.69921875
  res[folder]=dict(perfiles=len(cresta),maximos_m=cresta.tolist(),mediana_m=float(np.median(cresta)),p90_m=float(np.quantile(cresta,.9)))
  print(folder,len(cresta),res[folder]['mediana_m'],res[folder]['p90_m'])
 save(ent/'evidencia/altura_talud.json',res)
if __name__=='__main__':medir('riberas','orillas')
