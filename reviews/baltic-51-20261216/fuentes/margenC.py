from via import *
from suelo51 import aplicar
def marginal(k):
 m=next(z for z in read(D/'rutaM.json')if z['id']==k)
 p,q=np.asarray(m['feet']),np.asarray(m['target']);xy=q[::2]
 ids=near(xy,53)
 print(k,'vias',ids)
 for i in ids:
  fo=model(i)
  a=odol(i)
  print(i,Path(fo).name,[(round(l.resolution,3), len(l.faces))for l in a.lods][:7])
  if i not in hcat:
   ar=[t for t in inv if t['id']==i]
   print(ar[0].keys()if ar else 'sin')
 r=tab[lens(tab['matrix'][:,9::2]-xy)<17]
 print('cercanos',[(int(t['ids']),names[t['model']].split('/')[-1])for t in r if '/via/'not in names[t['model']]][:24])
if __name__=='__main__':
 aplicar();marginal('COMUNA');marginal('A120')
