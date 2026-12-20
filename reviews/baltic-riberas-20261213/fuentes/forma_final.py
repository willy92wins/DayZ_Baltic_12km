from ajuste_fino import *
import control_orillas
def decidir():
 s=afinar(np.load(stage/'alturas.npy'),2)
 assert not ((s!=g0)&(g0<=1.025)).any()
 assert not ((pisos(s)>6*np.tan(np.deg2rad(35)))&(pisos(g0)<=6*np.tan(np.deg2rad(35)))).any()
 control_orillas.sites=[17,103]
 vals=validacion(s)
 assert all(a['raices']==0 and max(a['bordes'])==0 and max(max(t) for t in a['diferencias'].values())<.0001 for a in vals.values())
 for p in (zones1[i]for i in range(len(zones1)) if zones1[i][0]['n'] in (17,19,101)):
  n=p[0]['n']
  for layer,db in enumerate(compiled()):
   target=components(evaluar(db,s,bounds(p,96)))
   orig=components(readw(n)[0])
   shapes=components(readw(n,'vista')[0]) if layer else orig
   old=[orig[i]for i in cases[n]]
   parts=[vecina(shapes[vecina(obj,shapes)],target)for obj in old]
   print(n,layer,parts)
   assert len(set(parts))==1
 np.save(U/'alturas_finales.npy',s)
 print('nodos',int((s!=g0).sum()))
if __name__=='__main__':decidir()
