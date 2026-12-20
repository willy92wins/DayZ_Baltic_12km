from vega import *
import revisita as rv
def ruta(box,tour,solo):
 poner()
 def feet(x,z):return [float(x),round(float(suelo1(np.array([[x,z]]))[0]),7),float(z)]
 a=[]
 def agregar(k,x,z,t):
  a.append(dict(id=k,feet=feet(x,z),target=t,alts=[feet(x+dx,z+dz) for dx,dz in ((.33,-.26),(-.32,.37),(.15,.55))]))
 rows={r['id']:r for r in read(O/'Baltic-Relieve-Fotos/indice.json')['items']}
 for j in ('T106B','T106','T107N','T105','ORE1','ORER','OR113'):
  if solo and j not in solo:continue
  if j=='ORER':agregar(j,7504.4,6653.6,[7507.6,8.35,6644.5])
  elif j=='T107N':agregar(j,11461.5,6834.,[11455.37,1.825,6822.36])
  else:
   x,y,z=rows[j]['frames'][0]['feet']
   agregar(j,x,z,rows[j]['target'])
 assert len(a)==(len(solo)or 7)
 filename='ruta'+tour[-1]+'.json';save(D/filename,a);rv.P=D
 rv.build(box,tour,filename)
if __name__=='__main__':ruta(sys.argv[1],sys.argv[2],sys.argv[3:])
