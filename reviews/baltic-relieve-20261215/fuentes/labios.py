from vanos import *
def medir_lados(c,root):
 vv,gg,ww,cc=fields(c)
 out={}
 for name,(ids,*_)in cursos.items():
  v=np.vstack([objnew(i,c[i])['vista'] for i in ids])
  sample=np.vstack([a+t*(b-a)for a,b in zip(v.transpose(1,0,2),np.roll(v,1,1).transpose(1,0,2)) for t in (.23,.47,.77)])
  ok=sample[:,1]>0
  tri=v
  edges=Counter(tuple(sorted((tuple(np.round(a,4)),tuple(np.round(b,4)))))for t in tri for a,b in zip(t,np.roll(t,1,axis=0)))
  ee=np.array([k for k,n in edges.items()if n==1])
  q=(ee[:,0,None]+np.array([.22,.47,.77])[None,:,None]*(ee[:,1,None]-ee[:,0,None])).reshape(-1,3)
  norm=normal(ee[:,1,::2]-ee[:,0,::2])[:,::-1]*[1,-1]
  sides=.035*np.repeat(norm,3,axis=0)
  pt=q[:,::2];a,b=pt-sides,pt+sides
  ta=lamina(vv,a);tb=lamina(vv,b)
  prev=np.minimum(ta,tb)
  top=np.maximum(suelo1(pt),lamina(gg,pt))
  jump=q[:,1]-np.maximum(prev,top)
  hits=jump>.045
  print(name,len(ee),hits.sum(),round(float(jump.max()),3),q[hits][:3].round(2).tolist())
  out[name]=np.c_[q[hits],jump[hits]].tolist()
 save(root/'bordes.json',out)
if __name__=='__main__':
 pasoT();d=D/sys.argv[1]
 c={int(i):r for i,r in read(d/'grupo.json').items()}
 medir_lados(c,d)
