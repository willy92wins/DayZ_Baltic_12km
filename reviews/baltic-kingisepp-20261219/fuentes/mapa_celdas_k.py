"""Descomponer los dos árboles de atributos en la zona de influencia."""
from mundo_k import *
def grupos(c,tes):
 idx=np.where(ens.orden==tes)[0][0]
 return c.grupo(idx)
def imprimir(root):
 esc=read(root/'seleccion.json')
 a,b,c=[ens.Mundo(p)for p in (MAPA,root/'intervencion/nativo/output'/WRP,root/'testigo/nativo/output'/WRP)]
 print('Celdas',esc['toca'],flush=True)
 reg={u['id']:u for u in esc['nuevos']+esc['cambios']}
 zona=ens.expandir(esc['toca'],1)
 for t in (0,1):
  x,y,z=[w.per if t else w.s['tiles'][0].ravel()for w in (a,b,c)]
  ix=np.where(y!=z)[0];bad=np.where((y!=z)&((x!=z)|(~zona)))[0]
  print(t,len(ix),'cambios, discrepancias',len(bad),'vecinas',np.where(zona&(x!=z))[0][:25])
  for i in ix[:45]:
   src,mod=grupos(c,i),grupos(b,i)
   print(i,'*'if i in bad else '-',bool(zona[i]),hex(x[i]),hex(z[i]),hex(y[i]),'máscara',hex(x[i]^z[i]),hex(z[i]^y[i]),len(src),len(mod),flush=True)
  for i in bad[:3]:
   src,mod=grupos(c,i),grupos(b,i)
   for g,w in ((src,c),(mod,b)):
    print(len(g),Counter(w.n[j].split('/')[1]for j in g['model']))
    q=[(u['ids'].item(),w.n[u['model']].split('/')[-1],np.round(u['matrix'][9:],2).tolist())for u in g if u['ids']in reg]
    print('tocados',len(q),q[:20])
   ij=[i+d for d in (-257,-256,-255,-1,0,1,255,256,257)]
   print('vecinos ',[(int(j),hex(x[j]),hex(z[j]),hex(y[j]),len(grupos(c,j)),len(grupos(b,j)))for j in ij])
if __name__=='__main__':imprimir(Z/sys.argv[1])
