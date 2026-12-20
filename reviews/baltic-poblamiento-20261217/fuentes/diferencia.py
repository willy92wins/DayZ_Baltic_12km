from lectura import *
def comparar(a,b,c,esc):
 mascara=expandir(esc['toca'],0)
 radio=expandir(esc['toca'],3)
 anillo=expandir(esc['toca'],1)
 o=np.argsort(c.obj['ids']);ids=c.obj['ids'][o]
 mal=[];fuera=[];iguales=0;eq=0
 for j in np.flatnonzero(radio[orden]):
  d=a.trozo(j)
  t=c.trozo(j)
  if d==t:iguales+=1
  elif vv.equivalent_point_order(bytes(d),bytes(t),c.obj,o,ids):eq+=1
  else:mal.append((int(orden[j]),len(d),len(t),int(mascara[orden[j]])))
  if not mascara[orden[j]]and t!=b.trozo(j):fuera.append(j)
 print('mapa base y testigo',iguales,eq,len(mal),mal[:8],'cambios fuera',len(fuera))
 d={}
 for k,x,y,z in [('primary',a.s['tiles'][0].ravel(),b.s['tiles'][0].ravel(),c.s['tiles'][0].ravel()),('secondary',a.s['tiles'][1].ravel(),b.s['tiles'][1].ravel(),c.s['tiles'][1].ravel()),('persistent',a.per,b.per,c.per)]:
  cambia=y!=z;w=np.flatnonzero(cambia&(x!=z))
  print(k,cambia.sum(),(cambia&~anillo).sum(),len(w),[(int(i),int(x[i]),int(y[i]),int(z[i]))for i in w[:5]])
  d[k]=np.where(cambia,y,x).reshape(256,256)
 for k in ('materials',):
  vals=[vv.Reader(w.secciones[k],time.monotonic()+15).tree(2,256,256)for w in (a,b,c)]
  print('tabla de texturas',np.sum(vals[0]!=vals[1]),np.sum(vals[1]!=vals[2]))
 for k in ('peaks',):
  va,vb,vc=[set(map(tuple,w.s[k]))for w in (a,b,c)]
  print('cumbres salen/entran',len(vc-vb),len(vb-vc),'previas diferentes',len((vc-vb)-va),len((vb-vc)&va))
  for li in (vc-vb,vb-vc):print('delta',[(int(p),int(r),round(float(q),3))for p,q,r in sorted(li)[:10]])
 print('clases',len(c.atributos),set(c.atributos).issubset(a.atributos),set(c.atributos).issubset(b.atributos))
 return d,mal,fuera
def mundo_base(root):return Mundo(root/'testigo/nativo/output/baltic_trial.wrp')
if __name__=='__main__':
 root=TALLER/sys.argv[1]
 a,b,e,esc=lectura(root)
 comparar(a,b,mundo_base(root),esc)
