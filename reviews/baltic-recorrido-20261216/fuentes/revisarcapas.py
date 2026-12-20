from territorio import *
ns=names+mdw['terreno']['catalogo']
def lista():
 reg=capa('fijos')
 ids=reg['ids'];sin={i for i,n in read(a0/'sin.json')}
 seen=set()
 for key in ['vista','gravaV','agua','grava','rail','firme']:
  u=np.unique(capa(key+'id'));print(key,len(u),len(capa(key)));seen.update(map(int,u))
 m=set(map(int,ids))-seen-sin;print(len(sin),len(m))
 print(Counter(n for i,n in read(a0/'sin.json')).most_common(6))
 for i in [*list(sin)[:2],16820583,16821152,16823666,16818343,16829320]:
  n=ns[reg[ids==i]['model'][0]]
  print(i,n,i in sin)
  if i not in sin and i not in [16820583,16821152,16823666]:continue
  if n.startswith('dz/'):b=data(n)
  else:
   k=next(k for k in range(3) if n.startswith(namespaces[k]+'/'))
   path=a0/list(mdw['archivos'])[k]
   with path.open('rb') as f:
    tab=pbo_table(f,path.stat().st_size)[1];row=tab[n[len(namespaces[k])+1:]];f.seek(row.offset);b=f.read(row.size)
  m=load(i,b)
  for l in m.lods:
   print('%g'%l.resolution,len(l.faces),[q.split(chr(92))[-1] for q in l.textures][:5],len(l.proxies))
if __name__=='__main__':lista()
