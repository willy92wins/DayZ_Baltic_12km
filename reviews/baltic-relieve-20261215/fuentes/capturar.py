from biomas import *
import revisita
def ruta(root,tour,places):
 rasante()
 def feet(x,z):return [float(x),round(float(suelo1(np.array([[x,z]]))[0]),7),float(z)]
 a=[]
 for el in lib:
  if places and el['id']not in places:continue
  x,y,z=el['frames'][0]['feet']
  if el['id']=='ZPUNTA':x,z=1430.96,1164.8
  alts=[feet(x+dx,z+dz) for dx,dz in ((.45,-.26),(-.32,.37),(.15,.55))]
  a.append(dict(id=el['id'],feet=feet(x,z),target=el['target'],alts=alts))
 assert len(a)==(len(places)or 47)
 n='ruta'+tour[-1]+'.json';save(D/n,a)
 revisita.P=D
 revisita.build(root,tour,n)
if __name__=='__main__':ruta(sys.argv[1],sys.argv[2],sys.argv[3:])
