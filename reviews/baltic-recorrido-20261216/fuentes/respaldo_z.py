from respaldo_x import *
def entregar():
 root=D/'recodos'
 q=read(root/'Baltic-Recorrido.json');edit=archivo/'edicion'
 editable('recodos',edit/'Recorrido-Z.zip')
 put(root/'edicion.npz',edit/'alturas-y-plantas-Y.npz',q['terreno']['edicion'])
 assert sha(root/'baltic_trial.wrp')==q['mundo']
 for ext,ref in (('.zip','373b9a5f1246a08c3ace27da3489fd766fd80a13ac662c29bd16c490ef2a60ac'),('.json','45fb7b07199b4bc4e59e6a57334d4b3e250f7559a916fbcd39320e45040ace90')):
  f=root/('Baltic-Recorrido'+ext)
  dest=O/f.name
  h=sha(f)
  if ext=='.zip':assert h==q['mapa']
  if sha(dest)!=h:
   assert sha(dest)==ref==sha(D/'cauces'/f.name)
   if ext=='.json':put(dest,archivo/'evidencia'/'Y'/f.name,ref)
   nuevo=dest.with_name('Baltic-Recorrido-Z'+ext)
   put(f,nuevo,h)
   assert sha(dest)==ref
   os.replace(nuevo,dest)
  assert sha(dest)==h;print(dest.name,h)
if __name__=='__main__':entregar()
