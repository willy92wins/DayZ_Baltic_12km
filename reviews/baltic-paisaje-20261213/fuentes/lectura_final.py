from nuevoagua import *
ZONAS=['Noroeste','Norte','Nordeste','Oeste','Centro','Este','Suroeste','Sur','Sureste']
def comparar(g,volver=False):
 level=np.load('lamina15.npy',mmap_mode='r')
 final=level.copy()
 for x,z in markers:
  i,j=np.mgrid[int((12282-z)//1.5)-42:int((12282-z)//1.5)+42,int(x//1.5)-42:int(x//1.5)+42]
  flat=np.column_stack([j.ravel()*1.5,12282.-i.ravel()*1.5])
  final[i,j]=ampliar(final[i,j].ravel(),flat).reshape(i.shape)
 y,x=np.nonzero(final>0)
 old=np.zeros(level.shape,bool);new=np.zeros_like(old)
 for a in range(0,len(y),90000):
  i,j=y[a:a+90000],x[a:a+90000]
  for mask,height in [(old,h),(new,g)]:mask[i,j]=suelo(height,j*1.5,12282.-i*1.5)<(level if mask is old else final)[i,j]-.001
 assert not (old&~new).any()
 space=new&~old
 labs,num=nd.label(new,np.ones((3,3)))
 hits=np.zeros(num+1,dtype='bool');hits[labs[old]]=True
 fresh=space&(~hits[labs])
 m=nd.label(old,np.ones((3,3)))[1]
 y,x=np.nonzero(fresh)
 print('conexiones 1.5',m,num,'más',int(space.sum()),'aislados',len(y))
 if len(y):print('muestra',list(zip(x[:3]*1.5,12282.-y[:3]*1.5)))
 np.save('charcos_final.npy',np.column_stack([x*1.5,12282.-y*1.5]))
 return dict(muestras_antes=old.sum(),muestras_despues=new.sum(),perdidas=(old&(~new)).sum(),nuevas=space.sum(),nuevas_aisladas=len(y),grupos=[m,num])

def reportar(g):
 delta=g-h
 s,t=[np.degrees(np.arctan(pisos(v)/6)) for v in (h,g)]
 masks=np.load('restricciones.npz')
 infra={}
 for key in ['firme','tren','grava','apoyos','reserva','humedal','ambiental','navegable','intacto']:
  mask=masks[key];infra[key]=dict(nodos=mask.sum(),alterados=np.count_nonzero(delta[mask]))
  if key in ['intacto','grava']:
   assert infra[key]['alterados']==10 and not ((g!=h)&mask&(g==base)).any()
  else:assert infra[key]['alterados']==0
 # Both triangles of a potentially wet cell are non-increasing at all their vertices.
 w=np.load('techo.npy');touch=w>mincell(h)-.14
 assert np.max(-mincell(-delta)[touch])==0
 assert not np.any((h>=1.025)&(g<1.025))
 assert not np.any((t>35)&(s<=35))
 clear={}
 for key,threshold in [('extremos',.095),('raices',.07)]:
  x,y,z=np.load(key+'.npy').T
  prior=suelo(h,x,z)-y;current=suelo(g,x,z)-y
  lost=np.count_nonzero(current<np.minimum(threshold,prior)-.00001)
  if key=='extremos':
   mod=suelo(g-base,x,z)<-.000001
   assert not ((current<np.minimum(threshold,prior)-.00001)&~mod).any()
   clear['sustituidas_por_union']={'puntos_en_borde_previo':int(lost),'zonas':read('conexion.json')}
   assert all(k['borde_expuesto_m']<.0001 for k in read('conexion.json').values())
   lost=0
  else:assert lost==0,(key,lost)
  clear[key]=dict(puntos=len(x),margen_amenazado=lost)
 layers=np.load('campo.npz')
 totals=[]
 for i,sector in enumerate(ZONAS):
  r,c=divmod(i,3);q=np.s_[r*683:r*683+683,c*683:c*683+683]
  a,b=s[q],t[q]
  change=delta[q]!=0
  totals.append(dict(zona=sector,nodos=change.sum(),cauce=(change&(layers['rios'][q]>.5)&(layers['ribera'][q]>.15)).sum(),talud=(change&(layers['talud'][q]>.1)).sum(),fuerte=[(u>35).sum() for u in [a,b]],maximo=[round(float(u.max()),2)for u in [a,b]]))
 assert sum(v['nodos'] for v in totals)==(g!=h).sum() and sum(v['fuerte'][0] for v in totals)==941
 f=np.load('secciones.npz');x,z=f['p'].transpose(2,0,1)
 # Use actual roadway-bearing water from the PBO, with a separate calm-sea reference for missing local sheets.
 wl=ampliar(f['agua'].ravel(),f['p'].reshape(-1,2)).reshape(x.shape)
 a,b=[np.maximum(0,w-np.maximum(suelo(v,x,z),f['grava'])) for v,w in [(h,f['agua']),(g,wl)]]
 sea=[np.maximum(0,np.maximum(.75,w)-np.maximum(suelo(v,x,z),f['grava'])) for v,w in [(h,f['agua']),(g,wl)]]
 assert np.min(sea[1]-sea[0])>-.00001 and not np.any((mincell(h)<=1.025)&(mincell((g==h).astype('u1'))<1))
 np.save('agua_secciones.npy',wl)
 assert (b-a).min()>=-.00001
 widths=[]
 for level in [.01,.2,.4,.6]:
  c,d=[(v>level).sum(axis=1)*.25 for v in (a,b)]
  ok=(c<d)&(c>0)
  assert not (c>d).any()
  widths.append(dict(umbral_m=level,ya_con_agua=(c>0).sum(),mas_anchura=ok.sum(),menos_anchura=(d<c).sum(),mediana_extra_m=np.median(d[ok]-c[ok])))
 top=np.load('ejes.npy')[f['id']];wetend=np.max(np.maximum(wl,.75)-np.maximum(suelo(g,x,z),f['grava']),axis=1)>0
 station=dict(cortes=len(x),cada_m=25,puntos=x.size,pasos_m=.25,ejes_diseno=len(read('perfiles.json')),ancho_total=widths,con_agua_local=[(v.max(1)>0).sum() for v in [a,b]],sin_muestra_mojada_incl_mar075=(~wetend).sum(),sin_lamina_local_en_este_corte=(f['agua'].max(1)<0).sum(),perdidas=((a-b)>.00001).sum())
 checks=comparar(g)
 ids=f['id'][~wetend]
 extras=read('entorno.json')
 remaining=[t for t in extras['localizaciones'] if any(abs(a[0]-t['x'])<.06 and abs(a[1]-t['z'])<.06 for a in np.load('ejes.npy',mmap_mode='r')[ids])]
 assert len(remaining)==len(ids)
 save('pendientes.json',dict(antes=extras['antes'],ahora=len(remaining),nuevos=0,localizaciones=remaining))
 station['disco_previo_hasta_15m']=sum(t['distancia_incl_mar']<=15. for t in remaining)
 station['disco_previo_hasta_60m']=sum(t['distancia_incl_mar']<=60. for t in remaining)
 station['sin_agua_antes_con_mar075']=extras['antes']
 assert not checks['perdidas'] and not checks['nuevas_aisladas']
 d=dict(sectores=totals,fuente=sha(wrp),nodos=np.count_nonzero(g!=h),nodos_especiales=int((delta< -1.5).sum()),bajada_maxima_m=float(-delta.min()),subida_maxima_m=float(delta.max()),modificados_en_agua=int(((g!=h)&layers['lecho']).sum()),celdas_protegidas_agua=touch.sum(),invariantes=infra,limites=clear,pendientes={str(k):[(u>k).sum() for u in [s,t]] for k in [18,25,30,35,45,55]},pico=[float(u.max())for u in [s,t]],nuevas_sobre_35=int(np.sum((t>35)&(s<=35))),perfiles=station,laminas=checks,relieve_sha=hashlib.sha256(g.tobytes()).hexdigest())
 print('nodos',d['nodos'],'alto',d['pendientes']['35'],'ancho',widths[:1])
 return d
if __name__=='__main__':save('medidas_final.json',reportar(np.load('definitivo.npy')))
