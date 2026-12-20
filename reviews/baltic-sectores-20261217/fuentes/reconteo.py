from reparto import *
def comparar(base,nuevo,guardar=True):
 entrada=read(D/(base+'.json'));ix=np.array([v['ix']for v in entrada])
 pos=raices[ix].astype(float);pos[:,::2]=np.array([v['pos'] for v in entrada])
 activ=np.array([v['cambio']for v in entrada])
 g=silueta(ix,pos,3.55)
 zero=sh.points(pos[:,::2]);selv=grupo_lineas(peatonal().values())
 ll=distancias(selv,g,2.);pl=distancias(selv,zero,2.)
 la=distancias(ejes_arbol(),g,3.5);pa=distancias(ejes_arbol(),zero,3.5)
 rd=distancias(obras(),g,2.)
 tr=distancias(ferro_arbol(),g,4.)
 grupo=defaultdict(list)
 v=bajo(ix,2.25)
 for k,q in enumerate(v):v[k]=sh.transform(q,lambda a:a+pos[k,::2]-xz[ix[k]])
 rm=distancias(selv,v,.75)
 ro=distancias(obras(),v,.75);re=distancias(ejes_arbol(),v,1.3)
 mirar={}
 for nombre,mask in [('senda',(ll<1.17)|(pl<1.30)),('pista',(la<1.82)|(pa<1.98)),('vial',rd<.52),('via',tr<2.8),('vista',rm<.22),('vtierra',re<.72),('vfirme',ro<.015)]:
  print(nombre,int((mask&activ).sum()),int((mask&~activ).sum()),flush=True)
  for j in np.flatnonzero(mask):grupo[j].append(nombre)
 for j in np.unique(np.r_[np.array(list(grupo),int),np.where(~activ)[0]]):
  ident=int(ix[j])
  mirar[str(ident)]=dict(ix=ident,pendiente=not activ[j],casos=grupo[j],libre=np.array([ll[j],pl[j],la[j],pa[j],rd[j],tr[j],rm[j],re[j],ro[j]]),tras=pos[j,::2])
 if guardar:(D/(nuevo+'.json')).write_bytes(enc(mirar))
 return mirar
if __name__=='__main__':comparar(*sys.argv[1:])
