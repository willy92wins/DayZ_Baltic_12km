"""Segunda visita. Replanteo local alrededor de medianeras y retirada de luminarias repetidas."""
from control_z import *
# Centros preferentes en el marco local de cada ciudad. Una parcela pequeña puede no admitirlos.
VERDE={
 'G':[(5.5,-37.4,(33,19,18)),(7.5,-41.3,(44,36))],
 'L':[(-20.1,44.9,(10,33,19,18)),(-66.6,39.2,(12,33,10,19)),(-19.1,40.4,(44,36)),(-63.7,36.1,(22,44,36)),(-55.7,22.4,(22,36))],
 'N':[(-60.2,42.45,(19,18,22)),(-79.25,26.67,(18,22)),(-125.,45.1,(33,19,18)),(-59.5,46.15,(36,)),(-79.19,22.45,(36,))]}
QUITAR={'L-D047','N-D049','N-D052'}
def repasar(k):
 u=read(T/'parques01'/(k+'.json'));a,b=u['altas'],u['cambios']
 p=Parque(k,'patios01');c=Decorar(k,'pies05');s=c.s
 assert {int(s.verde[i]['ids'])for i in p.mover}=={d['id']for d in b}
 c.det=[d for d in p.det if d['ref']not in QUITAR]
 assert all(d['uso'].startswith('lamp_')for d in p.det if d['ref']in QUITAR)
 # Conservar todos los trasplantes ya resueltos, incluida la escala original.
 for d in a+b:
  if 'raiz'in d:
   r=tipo_veg(N.index(d['path']))*norm(np.array(d['matrix'][:3]))
   p.ins(np.array(d['raiz'][::2]),r,d['especie'])
 mov=set(p.mover)
 presentes=[(x,r)for i,(x,r)in enumerate(zip(s.xz,s.rad))if i not in mov and norm(x-s.p)<180.]
 presentes.extend((np.array(d['raiz'][::2]),tipo_veg(N.index(d['path']))*norm(np.array(d['matrix'][:3])))for d in a+b if 'raiz'in d)
 def mobiliario():
  c.inicio=sh.STRtree([casco(o).buffer(.26 if o['clase_urbana']!='anexo'else .67)for o in c.det]+[q for o in c.det for q in salidas_obj(o)])
  c.duro=sh.STRtree([casco(o)for o in c.det])
  p.zonas[2]=sh.STRtree([casco(d)for d in c.det if d['clase_urbana']!='anexo'])
 mobiliario()
 if k=='L':
  c.test=sh.STRtree(c.prot+[sh.Point(x).buffer(max(r[0],.85*r[1])+.59) for x,r in presentes]+[g.buffer(.28)for g in c.plazas])
  for j,(nombre,x,z,ang,group)in enumerate([
   ('L-E01 · Cobertizo de leña',-22.8,47,24,[('misc_woodreserve',0,0,0)]),
   ('L-E02 · Retorno del reparto',-64.6,42.1,-15,[('misc_pallets2',0,0,0),('misc_boxwooden',0,-1.62,8)])]):
   n=len(c.det)
   if c.grupo(nombre,x,z,ang,group,2.1,(0,3,-4)):
    for i,d in enumerate(c.det[n:]):
     d['ref']='L-U%d%d'%(j+1,i+1)
     print(d['ref'],d['uso'],np.round(d['p']-s.p,2),round(d['variacion'],3))
    mobiliario()
   else:raise RuntimeError(('Sin encaje',nombre))
 nuevas=[]
 for j,(x,z,modelos)in enumerate(VERDE[k]):
  pt=s.p+[x,z];ref=k+'-R%02d'%(j+1)
  for md in modelos:
   # buscar_ajuste registra la primera raíz libre. Deshacer el registro si cae en otro jardín.
   d=p.buscar_ajuste(ord(k)*971+j,pt,md)
   if d and norm(d['raiz'][::2]-pt)<2.36:
    u0=dict(d,ref=ref,uso='vegetación')
    nuevas.append(u0)
    print(ref,md,np.round(d['raiz'][::2]-s.p,2))
    break
   if d:p.dic[p.clave(d['raiz'][::2])].pop()
  else:print(ref,'sin hueco')
 return dict(altas=p.cas+c.det+[d for d in a if 'raiz'in d]+nuevas,cambios=b)
def pulir(dest):
 for k in K:
  m=repasar(k)
  if dest!='estudio':save(T/dest/(k+'.json'),m)
  print(k,len(m['altas']),len(m['cambios']),flush=True)
if __name__=='__main__':pulir(*sys.argv[1:])
