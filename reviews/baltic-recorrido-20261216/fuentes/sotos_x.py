from perfilar import *
def donde(t):
 ns,reg=localizar()
 mask=np.array([n.startswith('dz/plants')for n in ns])
 row=np.flatnonzero(mask[reg['model']]);p=reg['matrix'][row,9::2].astype(float)
 hit=suelo(G0-t,*p.T);q=hit>.0001
 print('plantas',q.sum(),np.quantile(hit[q],[0,.5,.9,.99,1]))
 p=p[q];idx=row[q];c=limites()['agua'][where(*p.T)];p=p[c];idx=idx[c]
 print('ribera',len(p))
 w=[]
 for k in ('vista','agua'):
  v=capa(k)
  ok=ndi.maximum_filter((G0-t)>.00001,size=13)
  pts=v.mean(1)
  a,b=where(pts[:,0],pts[:,2]);u=ok[np.clip(a,0,2047),np.clip(b,0,2047)]
  level=lamina(v[u],p)
  print(k,int(u.sum()),(level>-65).sum());w.append(level)
 level=np.maximum(*w);g=suelo(G0,*p.T)
 caso=(level>0)&(g>level-.012)&(suelo(t,*p.T)<level+.19)
 print('riesgo',caso.sum(),Counter(ns[u].split('/')[-1]for u in reg['model'][idx[caso]]).most_common(10))
 np.save(a0/'proteger.npy',np.c_[p[:,0],level,p[:,1]][level>0])
if __name__=='__main__':donde(np.minimum(np.load(D/'t4.npy'),np.load(D/'t2.npy')))
