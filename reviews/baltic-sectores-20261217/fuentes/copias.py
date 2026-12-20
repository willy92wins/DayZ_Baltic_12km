from textura import *
def limites():
 p,hd,t,attrs=tabla();estad={}
 with p.open('rb') as f:
  for c in 'ms':
   ancho=16 if c=='m'else 8;fallos=Counter();total=Counter();cant=Counter()
   ult={};distintos=[]
   for j in range(32):
    izq=None
    for i in range(32):
     n=capa(i,j,c);a=t[n[len(world)+1:]]
     f.seek(a.offset);b=f.read(a.size)
     k,offset,head,mips=extraer(b);cant[(k,len(mips))]+=1
     dat=[np.frombuffer(x[3],'B').reshape(x[0]//4,x[0]//4,ancho)for x in mips[:5]]
     for r,z in enumerate(dat):
      v=z.shape[0]//4
      for b0,dirc in [(izq,'izq'),(ult.get(i),'arriba')]:
       if b0 is None:continue
       d=np.any(z[:,:v]!=b0[r] if dirc=='izq'else z[:v,:]!=b0[r],axis=2)
       if d.any():
        fallos[r]+=int(d.sum())
        if len(distintos)<12:distintos.append([i,j,dirc,r,int(d.sum())])
       total[r]+=int(d.size)
     izq=[g[:,-g.shape[0]//4:].copy()for g in dat];ult[i]=[g[-g.shape[0]//4:,:].copy()for g in dat]
   print(c,cant,total,fallos,distintos[:4],flush=True);estad[c]=dict(bloques=total,distintos=fallos,ejemplos=distintos)
 save(E/'solapes_dxt.json',estad)
if __name__=='__main__':limites()
