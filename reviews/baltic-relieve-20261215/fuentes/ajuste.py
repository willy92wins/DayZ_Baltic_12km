from biomas import *
def actualizar():
 root=D/'curso3'
 if not (root/'resultado.json').exists():
  rasante();preparo(root);out={}
  for n in ('Tosna_sur','Lyuta_este','Saba'):out.update(channel(n,root))
  finish(root,out)
 old=read(D/'roll1/terreno.json')
 cat=grupo()
 print(len(cat),len(old['catalogo']))
 assert sorted(r['name'] for r in cat.values() if 'path'in r)==old['catalogo']
 out=D/'roll1'
 pintar(out)
 assert not any(v['seco']for s in read(out/'pases.json').values() for v in s.values())
 assert sorted([[int(x),int(z),*row]for (x,z),row in patches.items()])==sorted(old['alturas'])
 print('REVISADO')
if __name__=='__main__':actualizar()
