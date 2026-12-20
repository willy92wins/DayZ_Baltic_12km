from respaldo_x import *
def entregar():
 root=D/'cauces'
 q=read(root/'Baltic-Recorrido.json');edit=archivo/'edicion'
 editable('cauces',edit/'Recorrido-Y.zip')
 put(root/'edicion.npz',edit/'alturas-y-plantas-Y.npz',q['terreno']['edicion'])
 assert sha(root/'baltic_trial.wrp')==q['mundo']
 for ext,ref in (('.zip','4e5ec81c3201e633e8d4232ac811f9dd96a6a5ec4c485e8828abe92ad47f11a6'),('.json','1ddca4db28a44183a37f91c4fc97ab5c9ac0ab82fd0d72e391f9654d4fe384e0')):
  f=root/('Baltic-Recorrido'+ext)
  dest=O/f.name
  h=sha(f)
  if ext=='.zip':assert h==q['mapa']
  if sha(dest)!=h:
   assert sha(dest)==ref==sha(D/'llanos'/f.name)
   if ext=='.json':put(dest,archivo/'evidencia'/'X'/f.name,ref)
   nuevo=dest.with_name('Baltic-Recorrido-Y'+ext)
   put(f,nuevo,h)
   assert sha(dest)==ref
   os.replace(nuevo,dest)
  assert sha(dest)==h;print(dest.name,h)
if __name__=='__main__':entregar()
