"""Grava en cubierta y satélite, sin elevar la calzada. Rodadas, sendas y claros de intimidad."""
from obra_n import *
TONOS={
 (99,91,77):'MG LB SL NI BA P07 P13 P14 P20 P27',
 (108,101,87):'NA TO PE SI PU KS IV',
 (111,106,89):'SH GD SE NJ SO KR P01 P04 P22 P26',
 (105,92,70):'VO PL VY SV SK BV P12 P15 P16 P21 P25'}
COLOR={k:np.asarray(rgb,float)for rgb,sub in TONOS.items()for k in sub.split()}
import suelo20 as so
from huellas20 import teselas
def zonas(esc):
 li=[]
 for k in BLOQUE:
  c=Ciudad(k);tono=COLOR.get(k,np.array([100.,90.,72.]))
  def pintar(nombre,g,w=.7,borde=.96,dt=0):
   if not g.is_empty:li.append((k+nombre,g,w,borde,tono+dt))
  for j,pl in enumerate(c.plazas):pintar('plaza'+str(j),pl,.24,1.35,3.)
  for j,(nombre,w,g)in enumerate(c.ejes):
   if nombre in ('Hasta el arcén','Arcén','Acera'):continue
   idt='-via'+str(j)
   pintar(idt,g,w*.886,.82 if w<1.7 else 1.21,-4. if w<1.5 else 0.)
   if w>1.82:
    # Dejar las dos bandas de rodadura algo más oscuras, a distinto ancho.
    for l in (-1,1):
     p=sh.offset_curve(g,l*(.89 if w>2.25 else .78),quad_segs=5)
     pintar(idt+'R'+str(l),p,.31 if l==1 else .27,.65,-10 if l==1 else -8)
  for j,(w,g)in enumerate(c.bocas):pintar('portico'+str(j),g,w*.94,.88,-4.)
  # Trabajar la cabecera de la bajada, nunca cambiar la playa ni la senda primitiva al embarque.
  if k=='P26':
   ram=eje_agua('P26')[-1];pintar('-rampa',substring(ram,0.,max(.5,ram.length-4.1)),.63,.88,-6.)
  for d in esc['nuevos']:
   if k!=d['k']or d['uso']in ('vegetación','muelle'):continue
   tag=d['ref'][len(k):];g=casco(d)
   if 'salidas'in d:
    pintar(tag+'-base',g.buffer(-.63),.36,.98,-9.)
    for j,b in enumerate(d['accesos']):
     vp=sh.LineString(b['p'])
     width=.71 if not j else .47
     if d['uso']=='taller'and not j:width=1.23
     pintar(tag+'-p'+str(j),vp,width,.97,-7. if j else -4.)
    for j,fr in enumerate(d['salidas']):pintar(tag+'-p'+str(j)+'-pie',sh.LineString(fr),.87,.85,-2.)
   elif d['clase_urbana']=='anexo':
    pintar(tag+'-aux',g,.12,.87,-8.)
    for j,fr in enumerate(d['puertas']):pintar(tag+'-aux'+str(j),sh.LineString(fr),.71,.88,-5.)
   elif d['clase_urbana']=='patio':
    alpha=.49 if d['uso'].startswith(('misc_well','misc_table','misc_woodtable')) else .21
    pintar(tag+'-uso',g,alpha,1.,-10.)
 return li
def pintar(i,j,ma,sa):
 X,_,_,Y=so.sk.ancho(i,j)
 x,y=np.meshgrid(X+np.arange(512)+.5,Y-np.arange(512)-.5)
 cerca=np.zeros_like(x,bool);rs=[]
 for tag,pol,w,p,rgb in so.zonas():
  a,b,c,d=pol.bounds
  if a-w-p-3.>X+512 or b-w-p-3.>Y or c+w+p+3.<X or d+w+p+3.<Y-512:continue
  m=(x>a-w-p-3.)&(x<c+w+p+3.)&(y>b-w-p-3.)&(y<d+w+p+3.)
  if not np.any(m):continue
  cerca|=m;rs.append((tag,pol,w,p,rgb))
 if not rs:
  return ma[:,:,:3],sa[:,:,:3],np.zeros(x.shape,'B'),x,y,np.zeros(x.shape,bool),{}
 w=np.zeros(x.shape,'B');test=np.zeros_like(w,bool)
 st=sa[:,:,:3].astype(float);masc=ma[:,:,:3].astype(float)
 mascaras={};a=x[cerca];d=y[cerca];pts=sh.points(a,d)
 v=.37*np.sin(.89*a+.57*d)+.43*np.sin(2.33*d-.49*a)+.46*np.cos(1.64*a+1.153*d)+.272*np.sin(2.68*d-1.42*a)
 n=.35*np.sin(.33*a+.147*d)+.37*np.cos(.17*a-.23*d)+.42*np.sin(.34*d-.18*a)
 uv=np.c_[a,d];alt=elev(uv);veto=(alt<1.46)|(calidad(uv)!=0)|sh.dwithin(so.lineas(),pts,2.53)
 peso=np.zeros(len(a));objetivo=st[cerca].copy()
 for tag,pol,w0,p,rgb in rs:
  a0,d0,a1,d1=pol.bounds
  dentro=(a>a0-w0-p-1.)&(a<a1+w0+p+1.)&(d>d0-w0-p-1.)&(d<d1+w0+p+1.)
  if not np.any(dentro):continue
  dist=sh.distance(pol,pts[dentro])
  a2,d2=a[dentro],d[dentro]
  z=dist-(v[dentro]*.256+n[dentro]*.191)*so.sk.sat(dist*.88)
  q=so.sk.sat((w0+p-z)/p)
  q=np.where(veto[dentro]|(q<.068),0.,q)
  tinte=rgb+v[dentro,None]*[4.,4.,3.]+n[dentro,None]*[6.,5.,4.]
  objetivo[dentro]=np.where((q>=peso[dentro])[:,None],tinte,objetivo[dentro])
  peso[dentro]=np.maximum(peso[dentro],q)
  tt=np.zeros_like(w,bool);tt[(Y-d2).astype(int),(a2-X).astype(int)]=(dist<w0*.56)&~veto[dentro]
  if tt.any():mascaras[tag]=tt
  test|=tt
 st[cerca]+=(objetivo-st[cerca])*peso[:,None]*.83
 masc[cerca]*=1.-peso[:,None]
 w[cerca]=np.where(peso>.0,np.rint(12*peso)+1,0).astype('B')
 bc=test.reshape(128,4,128,4).any((1,3)).repeat(4,0).repeat(4,1)
 t=w[cerca];t[bc[cerca]&(t==0)&~veto]=1;w[cerca]=t
 assert not w[cerca][veto].any()
 if test.any():assert np.min(w[test])>=10
 return np.uint8(np.rint(masc).clip(0,255)),np.uint8(np.rint(st).clip(0,255)),w,x,y,test,mascaras
def aplicar(caja,suelo):
 esc=read(T/caja/'obra.json')
 lista=zonas(esc)
 so.PAR=teselas(lista,so.sk.ancho)
 so.BASE=BASE;so.PARENT=MP;so.Z=T;so.previo=lambda:(None,H);so.zonas=lambda:lista
 print('Pares',len(so.PAR),'marcas',len(lista),flush=True)
 so.pintar=pintar
 so.preparar(T/suelo)
 m=read(T/suelo/'capas.json');ns=m['capas']
 assert m['antes']==MP and all(n.startswith('data/layers/')for n in ns)
 vistos={k for n,p in ns.items()for k in p['interior']}
 faltan=set(t for t,*_ in lista)-vistos
 casas=set(d['ref']for d in esc['nuevos']if 'salidas'in d)
 print('Edificios',len(casas),'cambios',sum(f['pixeles']for f in ns.values()),'cubiertos',len(vistos),'sin marca',len(faltan),sorted(faltan)[:13])
 error=[k+q for k in casas for q in ['-base','-p0-pie']if k+q not in vistos]
 assert not error,error
 assert not any(v['exterior'] for v in ns.values())
def comprobar_capas(prev,plan,suelo):
 from ribera_n import terreno_sv,dominio
 reg=read(T/plan/'obra.json');ref=read(T/prev/'obra.json')
 h=zona_alturas(reg)
 assert np.array_equal(h,terreno_sv()[0])
 assert [q for q in reg['nuevos'] if q['uso']!='vegetación']==[q for q in ref['nuevos'] if q['uso']!='vegetación']
 print('Elementos no vegetales estables',len([q for q in reg['nuevos'] if q['uso']!='vegetación']))
 pp=dominio()[1]
 for v in [H,h]:
  z=cot(pp,v)
  print('Mínima',z.min())
  assert np.min(z)>1.46
 lista=zonas(ref)
 utilizar(h)
 m=zonas(reg)
 assert len(m)==len(lista)
 for l,j in zip(m,lista):
  assert l[0]==j[0] and l[1].equals_exact(j[1],1e-8)and l[2:4]==j[2:4]and np.array_equal(l[4],j[4])
 print('Sin cambios de zonas',len(lista))
 d=read(T/suelo/'capas.json')
 print(len(d['capas']),sum(v['pixeles']for v in d['capas'].values()),d['union'])
 assert all(sha(T/suelo/'capas'/n)==v['despues']for n,v in d['capas'].items())
 save(T/plan/'conservacion.json',dict(obra=sha(T/plan/'obra.json'),plan_inicial=sha(T/prev/'obra.json'),zonas=len(lista),capas=len(d['capas']),mascaras=sha(T/suelo/'capas.json'),antes=float(cot(pp,H).min()),despues=float(cot(pp,h).min()),corte=1.46))
if __name__=='__main__':
 if sys.argv[1]=='mantener':comprobar_capas(*sys.argv[2:])
 else:aplicar(*sys.argv[1:])
