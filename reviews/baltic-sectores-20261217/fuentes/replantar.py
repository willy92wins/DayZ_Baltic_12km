from junqueras import *
def traslados():
 return read(D/'lugar3.json')+read(D/'junco.json')
def comprobar_pies(pts,ids,t):
 # Geometría efectiva de los troncos, no sólo la posición indicada en el editor.
 test=tipos[ids]=='tronco'
 r=np.zeros(len(ids))
 for m in np.unique(mi[ids[test]]):
  v=planta_modelo(int(m));ix=np.flatnonzero(mi[ids]==m)
  for a in range(0,len(ix),600):
   jj=ix[a:a+600]
   mat=ob['matrix'][sel[ids[jj]],:9].reshape(-1,3,3).astype(float)
   pf=np.einsum('ij,kjl->kil',v,mat)+pts[jj,None,:]
   z=suelo(pf[:,:,::2].reshape(-1,2),t).reshape(len(jj),-1)
   under=np.min(pf[:,:,1]-z,axis=1)
   r[jj]=np.minimum(0.,-.017-under)
 return r
def recolocar(t=None,m=None,salida=None):
 if t is None:t=definitivo()
 if m is None:m=traslados()
 mx=np.array([v['ix']for v in m]);dest=np.array([v['pos']for v in m])
 assert len(mx)==len(set(mx.tolist()))and all(v['cambio']for v in m)
 assert np.all([q['id']==ob['ids'][sel[q['ix']]]for q in m])
 assert not (set(ob['ids'][sel[mx]].tolist())&{17370980,17371112})
 # Pies a reajustar por el cambio de superficie y por los taludes de versiones antiguas.
 g0=celda(*xz.T);ix=np.flatnonzero(ndi.maximum_filter(t!=h,3)[g0])
 dz=suelo(xz[ix],t)-suelo(xz[ix]);afectado=ix[abs(dz)>.0005]
 rel=np.load(C/'apoyos.npz')['rel']
 fuerte=np.flatnonzero((rel>.091)|(rel<-.146))
 grupo=np.unique(np.r_[fuerte,afectado,mx])
 prev=puntos(sel[grupo]);pp=prev.copy()
 inds=np.searchsorted(grupo,mx)
 pp[inds,::2]=dest
 mov=np.zeros(len(grupo),bool);mov[inds]=True
 idx=celda(*pp[:,::2].T);v=grid(*pp[:,::2].T)
 reserva=vigente()['agua'][v]|vigente()['orillas'][v]|campo['navegable'][idx]|campo['apoyos'][idx]
 ground=suelo(pp[:,::2],t);antes=suelo(prev[:,::2])
 delta=ground-antes
 # Un ejemplar anterior bajo un puente puede estar enteramente por debajo de un tablero. No sacarlo a través de la calzada.
 cerca=np.flatnonzero((vial[idx]<15)&~mov)
 invadir=distancias(obras(),silueta(grupo[cerca],max_alt=4.4),2.1)<.70
 protegido=np.zeros(len(grupo),bool);protegido[cerca[invadir]]=True
 bajo=np.setdiff1d(np.load(C/'alertas.npz')['firme_ix'],np.load(C/'evitar.npy'))
 protegido|=np.isin(grupo,bajo)&~mov
 d=prev[:,1]-antes;auxiliar=(~reserva)&(~protegido)&(tren[idx]>5.2)&((d>.091)|(d<-.146))
 pp[:,1]+=np.where((abs(delta)>.0005)&~protegido,delta,0.)
 pp[auxiliar,1]=ground[auxiliar]+np.clip(d[auxiliar],-.054,.009)
 pp[mov,1]=ground[mov]+np.clip(d[mov],-.04,.0)
 alturas=comprobar_pies(pp,grupo,t);alturas[protegido|((reserva|~auxiliar)&~mov&(abs(delta)<.0005))]=0
 pp[:,1]+=alturas
 # Una sola cuantización, exactamente igual que la matriz nativa en almacenamiento.
 tr=ob['matrix'][sel[grupo]].astype(float)
 nuevo=(tr[:,9:]+(pp-prev)).astype('<f4')
 real=prev+(nuevo-tr[:,9:])
 activo=np.any(nuevo!=tr[:,9:],axis=1)
 assert np.all(np.floor(nuevo[:,::2].astype(float)/48.)==np.floor(tr[:,9::2]/48.))
 assert np.all(np.any(nuevo[mov,::2]!=tr[mov,9::2],axis=1))and not np.any(nuevo[~mov,::2]!=tr[~mov,9::2])
 assert np.all((abs(real[inds][:,::2]-dest)<.00055))
 err=real[:,1]-suelo(real[:,::2],t)
 assert np.max(err[mov])<.0011 and np.min(err[mov&(tipos[grupo]!='tronco')])>-.042
 assert not np.any(campo['apoyos'][idx][mov]|campo['navegable'][idx][mov])
 # Sin cambio de identificador, orientación, escala, tamaño o especie.
 payload=(salida if salida else C)/'vegetacion.npz'
 np.savez_compressed(payload,ix=sel[grupo[activo]],planta=grupo[activo],antes=tr[activo,9:].astype('<f4'),nuevo=nuevo[activo],traslado=mov[activo],tipo=mi[grupo[activo]])
 areas=[]
 for i,n in enumerate(ls):
  a,b=divmod(i,4);pos=pp[:,::2]
  zona=((pos[:,0]//3072)==b)&(((12288-pos[:,1])//3072)==a)
  areas.append(dict(sector=i+1,nombre=n,ajustes=int(np.sum(zona&activo)),movidas=int(np.sum(zona&mov)),tipos=Counter(tipos[grupo[zona&mov]].tolist())))
 out=dict(archivo=sha(payload),total=len(sel),modelos=len(cat),traslados=int(mov.sum()),por_tipo=Counter(tipos[grupo[mov]].tolist()),solo_cota=int((~mov&activo).sum()),fondo_ajustado=int((alturas<0).sum()),contactos_no_movidos=int((protegido&~activo).sum()),cubiertos_y_pasarelas=len(bajo),corregidos_previos=int((auxiliar&~mov&activo).sum()),raiz_paso_rango=[min(err[mov]),max(err[mov])],distancias=np.percentile(leng(real[mov,::2]-prev[mov,::2]),[0,25,50,90,95,100]),motivos=Counter(q['causas'][0]for q in m),sectores=areas)
 print(enc({k:v for k,v in out.items()if k not in ('sectores','archivo')}).decode(),flush=True)
 ((salida if salida else D)/'arbolado.json').write_bytes(enc(out))
if __name__=='__main__':recolocar()
