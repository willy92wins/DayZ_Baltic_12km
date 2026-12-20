"""Reutilizar los acabados aprobados. Regenerar el único atlas de señales y el de huellas."""
from material_k import *
from pintura_k import rotulos,desgaste
def producir(src,pal,raiz,salida):
 datos=read(raiz/'materia.json')
 d=pal/'texturas'
 d.mkdir(parents=True,exist_ok=True)
 def link(p,q,h):
  assert firma(p)==h
  if not q.exists():q.hardlink_to(p)
  assert q.samefile(p)
 for p in (src/'texturas').glob('*.png'):
  if not p.name.startswith(('huellas_','cartel_')):link(p,d/p.name,datos['src'].get(p.name,sha(p)))
 if not (d/'cartel_co.png').exists():rotulos(d)
 if not (d/'huellas_ca.png').exists():desgaste(d)
 cambios=['cartel_'+k for k in ('co','nohq','n')]+['huellas_ca']
 for k in cambios:
  n=k+'.png'
  assert n in datos['src'] and sha(d/n)!=datos['src'][n]
  datos['src'][n]=sha(d/n)
 for sub in ['texto','materiales']:
  (salida/sub).mkdir(parents=True,exist_ok=True)
  for n,a in datos['mat'].items():
   f=n+'.rvmat'
   link(raiz/sub/f,salida/sub/f,a['bin'if sub=='materiales'else'cpp'])
 for k,item in list(datos['paa'].items()):
  f=k+'.paa'
  if k in cambios:datos['paa'][k]=compilar(d/(k+'.png'),salida/'materiales')
  else:link(raiz/'materiales'/f,salida/'materiales'/f,item['paa'])
 assert (len(datos['mat']),len(datos['paa']))==(17,11) and all(sha(d/n)==s for n,s in datos['src'].items())
 save(salida/'materia.json',datos)
 print('Tres PAA ajustados',sha(salida/'materia.json'))
if __name__=='__main__':producir(*(Z/n for n in sys.argv[1:]))
