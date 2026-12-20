from arcos import *
def insertar(k):
 t=arc(k);i=ids0[k];m=getmodel(i)
 pos=pose(i)[3]
 additions=t-pos
 assert len(m.lods)==4
 for l in m.lods:
  if l.resolution<10:layer(l,additions,fj.GRAVEL)
  elif abs(l.resolution-3e15)<1e9:layer(l,additions,fj.BED,True)
  elif abs(l.resolution-1.e13)<1.e9:
   antes=len(l.selections)
   blocks(l,t,pos)
   count=len(l.selections)
   assert antes<count<500 and l.properties['autocenter']=='0'
 # Keep the existing point bounds and origin. This model is used only once.
 print(k,i,len(t),antes,count)
 return m,dict(zona=k,caras=len(t),piezas=count,anteriores=antes,fuente_mlod=registry[i][0]['source']),t
if __name__=='__main__':
 bake(P/sys.argv[1],{i:insertar(k) for k,i in ids0.items()})
