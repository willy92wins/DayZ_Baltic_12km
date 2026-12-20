from galeria_k import *
def prueba():
 v=E/'visita21';p=read(v/'prueba.json')
 assert p['mapa'].startswith('504f2efb')and p['liberado']and p['prueba']['sin_foto']==['V02']
 d=read(v/'orientacion.json')
 filas=[]
 for k,x in sorted(p['imagenes'].items()):
  jpg=(v/'fotos'/(k+'.jpg')).read_bytes()
  assert sha(v/'fotos'/(k+'.jpg'))==x['sha256']
  z,=[u['sector']for u in d['support']if u['id']==k]
  n='DayZ/504f2efb/'+k+'.jpg'
  put(OUT/n,jpg)
  filas.append(dict(id=k,titulo=d['names'][k],sector=z,origen='DayZ',archivo=n,mapa=p['mapa'],sesion='visita21',sha256=x['sha256'],pies=x['pies'],foco=x['foco'],real=x['leidos'][0][:3]))
 assert len(filas)==18
 pagina(filas,'V04','DayZ · 504f2efb · Primera revisión de obra',p['mapa'],'Primera.html','Kingisepp-Primera.zip','Primera revisión en el mapa. Consulta las 18 tomas válidas anteriores a los ajustes de acera, acabados y oficina. Falta V02 porque la calzada elevada desplazó al personaje. Cada imagen es una captura original a la altura del jugador.',[*comparar(),'Estudio/K01-frente.png','Estudio/K02-via.png'])
if __name__=='__main__':prueba()
