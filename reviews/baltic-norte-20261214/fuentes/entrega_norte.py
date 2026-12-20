from paquete_norte import *
from copy import deepcopy
def place(from_,to):
 if not to.exists():
  with from_.open('rb') as f,to.open('xb') as g:
   import shutil
   shutil.copyfileobj(f,g,1<<20)
 assert sha(from_)==sha(to)
def close():
 control=read(root/'relectura.json')
 graph=read(P/'zip3.json')
 pkg=dist/'Baltic-Norte.zip'
 assert graph['zip_releido'] and sha(pkg)==graph['zip']
 pbo=read(P/'pbo3.json')
 study=read(P/'reporte.json');tri=read(P/'nativos.json')
 assert sha(root/'certified.wrp')==control['wrp'] and control['origen']==refm['mundo']
 assert control['hash_viales']==m0['controles']['hash_viales'] and control['hash_clases']==m0['controles']['hash_clases']
 assert control['catalogo_sha256']==m0['controles']['catalogo_sha256'] and control['fallos_pose']==0
 assert pbo['narva_trial.pbo']['resto']==m0['contenido_retenido_sha']
 assert len(pbo['baltic_water_v30.pbo']['modelos'])==7
 assert read(P/'prueba_atlas.json')['errors']==[]
 joins=deepcopy(m0['uniones'])
 for key in ['visible','contacto']:
  info=study[key]
  assert info['union_Z1'] and info['ahora']['centro_paso'] and not info['charcos_en_bandas']
  joins['Z1'][key].update(info['enlace'])
 assert control['vegetacion']['reajustes']==len(np.load(root/'plantas.npz')['id'])==138
 assert not any(v for k,v in study['terreno']['mascaras'].items() if k!='humedal')
 compare=dict(entrada=m0['mundo'],salida=control['wrp'],nodos=study['terreno']['nodos'],objetos_conservados=control['objetos'],vegetacion=control['vegetacion'],coordenadas_horizontales_iguales=True,carreteras_iguales=True,via_igual=True,clases_iguales=True)
 manifest=dict(unidad=m0['unidad'],fecha='2026-12-14',estado='Variante privada. Zhelcha desde la boca al lago. Comprobada localmente, con malla anterior.',fichero=pkg.name,mapa=graph['zip'],bytes=graph['bytes'],archivos=graph['archivos'],mundo=control['wrp'],padre=m0['mapa'],malla=m0['malla'],malla_generada_con_mundo=m0['malla_generada_con_mundo'],malla_corresponde_a_este_mundo=False,probado_en_cliente=False,probado_en_servidor=False,zip_releido=True,resto_recursos_narva_iguales=True,contenido_retenido_sha=pbo['narva_trial.pbo']['resto'],controles=control,medidas=study,agua=pbo['baltic_water_v30.pbo'],uniones=joins,uniones_revisadas=['Z1'],uniones_heredadas=[n for n in joins if n!='Z1'],pbo=pbo,comparacion=compare,modelos_leidos=tri,visor_sha=sha(P/'Baltic-Norte.html'))
 save(dist/'Baltic-Norte.json',manifest)
 for path in [pkg,dist/'Baltic-Norte.json',P/'Baltic-Norte.html']:place(path,O/path.name)
 print('publicado local',sha(O/pkg.name),control['wrp'],sha(O/'Baltic-Norte.json'))
if __name__=='__main__':close()
