from ajuste_boca import *
import saba_forma as fuente
def prueba2():
 base=Path(fuente.__file__).read_text(encoding='utf8')
 for k in (.62,.93,1.18):
  text=base.replace("smin(d,l,.28)","smin(d,l,"+str(k)+")").replace("1.7,smin", "1.7,smin")
  for a,b in [("3.44+.34*mix","3.85+.08*mix"), ("5362.05)/6.32","5362.45)/6.34"),("mix(4822.-x,0.,6.)*mix(s,-26.4,-20.4)", "mix(4824.-x,0.,2.85)*mix(s,-31.2,-26.3)"),
    ("4806,5358):lim[i]=(-.12","4806,5358):lim[i]=(-.212"),
    ("return t\ndef grava", """t[celda(4800.,5358.)]=1.882
 t[celda(4806.,5352.)]=1.944
 t[celda(4818.,5358.)]=1.848
 return t
def grava"""),
   ("y=mask*(de-b+.054)-.054", """ajuste=mix(s,-30.,-24.)*mix(2.-s,1.,9.)
 ue=ndi.gaussian_filter(de.reshape(55,43),.73).ravel()
 de+=ajuste*(ue-de-.013)
 y=mask*(de-b+.054)-.054""")]:
   assert a in text;text=text.replace(a,b)
  s={"__name__":"test"};exec(compile(text,'variar','exec'),s)
  t=s['molde']();p=s['grava'](t);print(k,len(p));comparar(p,np.vstack([superficie(),prim()[0]]),t)
  (D/('saba_prueba_'+str(k)+'.py')).write_text(text,encoding='utf8')
if __name__=='__main__':prueba2()
