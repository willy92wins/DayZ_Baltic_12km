from olas import *
def preparar_estrechos():
 p=C/'estrechos.npz'
 if p.exists():
  with np.load(p)as r:return {k:r[k]for k in r.files}
 sel,todo,dc,zona,nivel,real=seleccion()
 # Sólo márgenes de los brazos que comparten el plano del mar y ya se mojan con el oleaje.
 en=(zona==1)&(real==.75)&(abs(dc)<18)&~vigente()['respeto']
 sel&=en&~todo&~campo['isla']&~campo['nucleo']
 hh=final()
 actual=(hh<.75)
 alto=hh<.85
 da=ndi.distance_transform_edt(~alto)-ndi.distance_transform_edt(alto)
 db=ndi.distance_transform_edt(~actual)-ndi.distance_transform_edt(actual)
 # Localizar surcos que aparecen y desaparecen al bajar la ola.
 inquieto=sel&(hh>.54)&(hh<.85)&(ndi.gaussian_filter(actual.astype(float),1.2)>.15)
 perfil=ndi.gaussian_filter((.76*da+.24*db),.79)
 franja=ndi.maximum_filter(inquieto,5)&sel
 datos=dict(sel=sel,perfil=perfil,base=hh,franja=franja,aplicar=inquieto,dc=dc)
 np.savez_compressed(p,**datos);return datos
def simple(antes,propuesto):
 # Sólo añadir vértices húmedos ya alcanzados por las olas. El anillo de seis vecinos debe contener un segmento de tierra y otro de agua.
 estado=antes.copy()
 for _ in range(3):
  actual=0
  for i0 in range(2):
   for j0 in range(2):
    ix,jx=np.where(propuesto[i0::2,j0::2]&~estado[i0::2,j0::2])
    if len(ix)==0:continue
    ix,jx=ix*2+i0,jx*2+j0
    pinta=np.stack([estado[ix+dr,jx+dc]for dr,dc in [(-1,-1),(-1,0),(0,1),(1,1),(1,0),(0,-1)]],axis=1)
    valido=(pinta!=np.roll(pinta,1,1)).sum(1)==2
    estado[ix[valido],jx[valido]]=True;actual+=int(valido.sum())
  if not actual:break
 return estado
def canal(offset,scale):
 p=preparar_estrechos();mask=p['franja'];old=p['base']
 limita=np.load(C/'hl.npy');t=limita.copy()
 with np.load(C/'zonacosta.npz')as r:t[r['zona']==1]=old[r['zona']==1]
 signed=p['perfil']
 dest=.75+scale*(signed+offset)
 # Redondear el fondo sin subirlo. No elevar el plano mojado por encima de la marea.
 profundo=old<=.75
 dis=ndi.distance_transform_edt(p['sel']).clip(0,2.)
 fuerza=ndi.gaussian_filter(p['aplicar'].astype(float),.8)
 fuerza=np.minimum(dis*.76,np.minimum(fuerza*4.4,1.))
 target=np.where(profundo,np.minimum(dest,np.minimum(old,.585)),dest)
 a=np.where(~profundo&(old<.85),np.minimum(target,.827),np.where(old>=.85,np.maximum(.91,target),target))
 a=np.maximum(a,np.minimum(old,.417));a=np.minimum(a,old+.089)
 new=old+np.clip(a-old,-.364,.16)*fuerza
 new[old>=.85]=np.maximum(new[old>=.85],np.minimum(.89,old[old>=.85]))
 new[old>=1.]=np.maximum(new[old>=1.],np.minimum(1.015,old[old>=1.]))
 new[old<=1.]=np.minimum(new[old<=1.],np.maximum(.984,old[old<=1.]))
 new[old<.45]=old[old<.45]
 new[(old>=.75)&(old<.85)]=np.minimum(new[(old>=.75)&(old<.85)],old[(old>=.75)&(old<.85)])
 new[~mask]=old[~mask]
 finalwet=simple(old<.75,new<.75)
 no=(new<.75)&~finalwet
 new[no]=np.minimum(old[no],.765)
 new[(abs(new-.75)<.008)&finalwet]=.742
 new[(abs(new-.75)<.008)&~finalwet]=.758
 t[mask]=new[mask]
 assert np.all((t<.85)==(old<.85))
 assert np.all((t<1.)==(old<1.))
 assert not np.any((t!=old)&(hum|rv|campo['navegable']|campo['apoyos']))
 assert not np.any((old<.75)&(t>=.75))
 assert not np.any((t>=.75)&(old<.65))
 assert np.all((old>=.75)|(t<=old))
 assert np.all([a[:1]==b[:1]for a,b in zip(piezas(t,.75),piezas(old,.75))])
 print('cambios',np.sum(t!=old),np.sum((t<.75)&(old>=.75)),np.sum((t<.65)&(old>=.65)),flush=True)
 return t
def escribir(k,t):
 np.save(C/(k+'.npy'),t)
 b=ola(t)
 (D/(k+'_olas.json')).write_bytes(enc(b))
if __name__=='__main__':escribir(sys.argv[1],canal(*map(float,sys.argv[2:])))
