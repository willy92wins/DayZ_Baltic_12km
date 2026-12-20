from cortes import *
# Selected passages followed both on the visual layer and the contact layer.
# Edge and headwater flags are kept distinct. Two coincident axes do not create an extra gap.
through={1,3,6,18,55,56,68,70,71,75,76,80,90,91,93,94,97,106,109}
terminal={32,64,72,85,89,92,96,108,115}
low={9,10,13,15,28,30,31,33,37,39,40,42,45,46,51,52,58,59,60,61,63,74,77,79,87,110,111,116}
def keyid(k,j):
 return {5:['PK'],100:['PK'],17:['O1'],19:['O1'],20:['O2','O3'],27:['O4'],43:['T1'],44:['T2'],53:['S1'],54:['Z1'],66:['SU'],73:['SA'],82:['L3','L2','L1'],83:['LE'],86:['VR'],101:['TI1','TI2','TI3']}[k][j]
fixes={5:'PK',17:'O1',20:'O2',24:'O3',27:'O4',43:'T1',44:'T2',53:'S1',81:'L1',82:'L2',84:'L3',101:'TI1',102:'TI2',103:'TI3'}
def linked(v,shape):
 parts=components(v)
 if not parts:return Polygon()
 return max(parts,key=lambda b:b.intersection(shape).area)
def main(p):
 k=p[0]['n'];w,b=readw(k);v,_=readw(k,'vista');a=components(w)
 q=components(v)
 sub=aix[(aix[:,7]==p[0]['key'])&(aix[:,6]>=p[0]['s']-65)&(aix[:,6]<=p[-1]['s']+65)]
 def getlocal(arr,sgn):
  sel=sub[sub[:,6]<p[0]['s']-12] if sgn<0 else sub[sub[:,6]>p[-1]['s']+12]
  if not len(sel):return []
  points=sh.points(sel[:,:2])
  return sorted([(i,float(min(sh.distance(e,points))))for i,e in enumerate(arr) if e.area>3],key=lambda it:it[1])[:2]
 def follow(arr):
  le=getlocal(arr,-1);ri=getlocal(arr,1)
  if not le or not ri:return None
  return min([(round(x+y,1),i)for i,x in le for j,y in ri if i==j],default=None)
 data={}
 if k in through:
  for key,layer in [('contacto',a),('vista',q)]:
   item=follow(layer)
   data[key]=item
 if k in low:
  local=sh.union_all([w,b])
  data['conectado_referencia']=follow(components(local))
 return data
def pre():
 assert set(p[0]['n']for p in zones1)==through|terminal|low|set(cases)
 result=[]
 for p in zones1:
  k=p[0]['n'];d=main(p)
  if k in through:print(k,d['contacto'],d['vista'])
  elif k in low and d['conectado_referencia']:print('bajo',k,d['conectado_referencia'])
  result.append(dict(ix=k,revisado=d))
 save(U/'trazas.json',result)
if __name__=='__main__':pre()
