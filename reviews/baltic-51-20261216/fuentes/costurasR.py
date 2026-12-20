from juntasR import *
def medir(i,j,idx,fn=comp):
 a,b=[fn(n)[idx].reshape(-1,3)for n in (i,j)]
 ix=np.unique(a[cKDTree(b).query(a)[0]<.0001],axis=0)
 near=b[cKDTree(b).query(ix)[1]]
 d=ix-near
 ab=ix.astype('<f4');bb=near.astype('<f4')
 return dict(a=i,b=j,n=len(ix),altura=float(np.max(abs(d[:,1]),initial=0.)),planta=float(np.linalg.norm(d[:,::2],axis=1).max(initial=0.)),motor_xz=float(np.linalg.norm((ab-bb)[:,::2],axis=1).max(initial=0.)),motor_y=float(abs((ab-bb)[:,1]).max(initial=0.)))
def run():
 g=[id_prev,*newIds,*before,16828843]
 for idx in (1,3):
  st=[medir(i,j,idx)for i,j in zip(g,g[1:])]
  print(idx,'h',max(t['altura']for t in st),'xz',max(t['planta']for t in st),'f32',max(t['motor_xz']for t in st),max(t['motor_y']for t in st))
  print([(t['a'],t['n'],round(t['planta'],8))for t in st if t['motor_xz']>0. or t['n']!=2])
if __name__=='__main__':run()
