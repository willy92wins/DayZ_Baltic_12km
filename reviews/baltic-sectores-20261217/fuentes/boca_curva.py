from ajuste_boca import *
def forma_baja():
 nueva=(D/'saba_prueba_0.93.py').read_text(encoding="utf-8")
 bloque=""" # El labio del remanso enlaza con la orilla alta sin una recta en la diagonal de 6 m.
 c=np.array([[4802.1,5365.5],[4802.35,5362.],[4802.23,5359.5],[4802.78,5357.73],[4804.15,5356.29],
   [4805.6,5355.94],[4807.56,5356.74],[4809.5,5359.26],[4811.41,5361.1],[4813.21,5361.23],
   [4815.64,5360.41],[4817.8,5359.7],[4819.37,5358.77],[4820.24,5357.24],[4820.44,5355.2],[4820.53,5353.4],[4820.77,5351.2],[4821.5,5349.2]])
 L=cum(c);cv=CubicSpline(L,c);r=np.linspace(0.,L[-1],3001);pts=cv(r)
 dd,ix=cKDTree(pts).query(q)
 d=np.sign(cruza(cv(r[ix],1),q-pts[ix]))*dd
 rel=mix(5366.6-z,0.,6.)*(1-mix(dd,1.74,4.45))*mix(x,4799.,4802.)
 lateral=1.7-.216*d+.013*d*d
 de=de*(1-rel)+lateral*rel
 mask=np.maximum(mask,rel*mix(4824.-x,0.,2.8)*mix(z,5352.,5354.))
 y=mask*(de-b+.054)-.054"""
 assert nueva.count(' y=mask*(de-b+.054)-.054')==1
 return nueva.replace(' y=mask*(de-b+.054)-.054',bloque)
def comparar_version():
 nueva=forma_baja()
 for i,adj in enumerate([0.,.26,.51]):
  text=nueva.replace('4811.41,5361.1','4811.41,'+str(5361.1+adj)).replace('4813.21,5361.23','4813.21,'+str(5361.23+adj)).replace('4809.5,5359.26','4809.5,'+str(5359.26+adj))
  s={"__name__":"test"};exec(compile(text,'variar','exec'),s)
  t=s['molde']();p=s['grava'](t);print(i,len(p));comparar(p,np.vstack([superficie(),prim()[0]]),t)
  (D/('saba_candidato'+str(i)+'.py')).write_text(text,encoding='utf8')
if __name__=='__main__':comparar_version()
