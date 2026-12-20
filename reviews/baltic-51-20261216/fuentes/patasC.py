from margenC import *
def localroads(k,dist=39):
 m=next(z for z in read(D/'rutaM.json')if z['id']==k)
 p,q=np.asarray(m['feet']),np.asarray(m['target']);xy=q[::2]
 R=tab[lens(tab['matrix'][:,9::2]-xy)<dist]
 inside=[int(t['ids']) for t in R if names[t['model']].startswith(world+'/')and not '/streams/' in names[t['model']]]
 return R,inside,p,q
def probe(k):
 R,ids,p,q=localroads(k)
 print(k,len(ids))
 for i in ids[:3]:
  print(model(i),i,i in hcat)
  obj=odol(i)
  for l in obj.lods: print([round(l.resolution,3),len(l.faces),[t[-27:]for t in l.textures[:5]]])
if __name__=='__main__':probe('COMUNA');probe('A120')
