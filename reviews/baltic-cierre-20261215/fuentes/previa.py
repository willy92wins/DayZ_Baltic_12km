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
 pkg=dist/'Baltic-Tigoda.zip'
 assert graph['zip_releido'] and sha(pkg)==graph['zip']
 pbo=read(P/'pbo3.json')
 study=read(P/'reporte.json');tri=read(P/'real.json')
 assert sha(root/'certified.wrp')==control['wrp'] and control['origen']==refm['mundo']
 assert control['hash_viales']==m0['controles']['hash_viales'] and control['hash_clases']==m0['controles']['hash_clases']
 assert control['catalogo_sha256']==m0['controles']['catalogo_sha256'] and control['fallos_pose']==0
 assert pbo['narva_trial.pbo']['resto']==m0['contenido_retenido_sha']
 assert len(pbo['baltic_water_v30.pbo']['modelos'])==4
 assert read(P/'prueba_atlas.json')['errors']==[]
 joins=deepcopy(m0['uniones'])
 for key in ['visible','contacto']:
  assert study[key]['ahora']['tramo'] and not study[key]['ahora']['charcos_m2']
  assert study[key]['B']['margen_04'] and study[key]['S']['margen_04']
 assert control['vegetacion']['reajustes']==len(np.load(root/'plantas.npz')['id'])==44
 assert not any(v for k,v in study['terreno']['mascaras'].items() if k!='firme')
 assert study['terreno']['bases_m2_alteradas']==0
 compare=dict(entrada=m0['mundo'],salida=control['wrp'],nodos=study['terreno']['nodos'],objetos_conservados=control['objetos'],vegetacion=control['vegetacion'],coordenadas_horizontales_iguales=True,carreteras_iguales=True,via_igual=True,clases_iguales=True)
 manifest=dict(unidad=m0['unidad'],fecha='2026-12-15',estado='Variante privada. Tigoda y cruces. Comprobada localmente, con malla anterior.',fichero=pkg.name,mapa=graph['zip'],bytes=graph['bytes'],archivos=graph['archivos'],mundo=control['wrp'],padre=m0['mapa'],malla=m0['malla'],malla_generada_con_mundo=m0['malla_generada_con_mundo'],malla_corresponde_a_este_mundo=False,probado_en_cliente=False,probado_en_servidor=False,zip_releido=True,resto_recursos_narva_iguales=True,contenido_retenido_sha=pbo['narva_trial.pbo']['resto'],controles=control,medidas=study,agua=pbo['baltic_water_v30.pbo'],uniones=joins,uniones_revisadas=[],uniones_heredadas=list(joins),pbo=pbo,comparacion=compare,modelos_leidos=tri,visor_sha=sha(P/'Baltic-Cauce.html'))
 save(dist/'Baltic-Tigoda.json',manifest)
 m=P/'mundo04/privado'
 m.mkdir(parents=True,exist_ok=True)
 save(m/'verified.json',dict(sha256=manifest['mapa'],addon_sha256=manifest['archivos'],wrp_sha256=manifest['mundo'],regenerated=False,navmesh=manifest['malla'],package=str(pkg),zip_readback=True,verified=manifest['zip_releido']))
 print('previa verificada',sha(pkg),control['wrp'])
if __name__=='__main__':close()
