from lugares16 import *
def solares():
 d=read(E/'variantes.json')['clases']
 ns={v['original']:k for k,v in d.items()if v.get('existentes')}
 a=np.memmap(WPFILE,mode='r',dtype=ca.DTYPE,offset=A['offset'],shape=(A['objetos'],))
 assert len(a)==2586404
 out=[]
 for p,k in ns.items():
  indices=np.flatnonzero(a['model']==N.index(p))
  assert len(indices)==d[k]['existentes']
  for j in indices:
   row=a[j];pos=row['matrix'][9::2]
   dis,i=min((float(np.linalg.norm(pos-lugar(i).o)),i)for i in range(1,17))
   out.append(dict(id=int(row['ids']),modelo=p,alternativa=k,centro=pos.round(2),cerca=lugar(i).d['localidad'],distancia_m=round(dis,1)))
   print(k,int(row['ids']),pos.round(1),out[-1]['cerca'],round(dis,1))
 save(E/'casas.json',out)
if __name__=='__main__':solares()
