"""Paquete de edición de la zona de mercado y almacén. Mantiene operativos los índices previos."""
import plaza as pk
from paquete_r import *
from edicion_k import EDIT,huella,Flujo,zipadd,final,comprobar_edicion
FUENTES='plaza cotas_r traza_r perimetro_r atlas_r apoyos_r oficios_r ribera_r cuadra_r cobertizo_r apartadero_r escena_r estudio_r compilar_r replanteo_r paseo_r sector_r paquete_r inventario_r edicion_r camaras_r contencion_r canonico_r celda_r zahorra_r cartas_r revision_r asiento_r cierre_grava_r'.split()
def aportes(root,pasos,lote,compar,piso):
 m=read(root/pk.MAN);pub=read(root/'Baltic-Hitos.json')
 assert m['zip_releido'] and m['padre']==pk.ID0 and m['malla_sin_regenerar'] and m['mundo']==pub['mundo'] and m['mapa']==pub['mapa']
 repo,add=delta(root,pasos,lote,compar,piso)
 assert {k:sha(p)for k,p in (repo|add).items()}==m['pbo'][PBO]['recursos']
 assert len(pub['entornos'])==5 and len(pub['integrados'])==6 and not pub['reservados_en_esta_rama']
 assert pub['entorno_m01']['sha']==sha(pk.D0/'registro_plaza.json')
 put(root/'registro_plaza.json',(pk.D0/'registro_plaza.json').read_bytes())
 mods={}
 def track(path,data,h=None):
  assert path not in mods and data.is_file(),path
  mods[path]=data,h
 track('kingisepp/registro_kingisepp.json',root/'registro_kingisepp.json',pub['kingisepp']['sha'])
 track('kingisepp/registro.json',root/'registro_kingisepp.json',pub['kingisepp']['sha'])
 track('kingisepp/Baltic-Hitos.json',root/'Baltic-Hitos.json')
 track('kingisepp/paquete_previo_a_visita.json',root/pk.MAN)
 track('kingisepp/LEEME.md',pk.F0/'EDICION-R.md')
 track('kingisepp/plaza/PLAN.md',pk.RA/'PLAN.md')
 track('kingisepp/plaza/base.json',pk.EV/'base.json')
 track('kingisepp/mundo/'+WRP,repo[WRP],m['mundo'])
 track('kingisepp/plaza/wrp.json',compar/'wrp.json')
 track('kingisepp/plaza/medidas1/vias.npz',pk.T/'medidas1/vias.npz')
 track('kingisepp/plaza/revision.json',pasos/'revision.json')
 track('kingisepp/plaza/canto.json',pasos/'canto.json')
 track('kingisepp/plaza/rehechos.json',pasos/'rehechos.json')
 for n in FUENTES:track('kingisepp/plaza/fuentes/'+n+'.py',pk.F0/(n+'.py'))
 for n in ['obra','recorridos','vereda','paseo','lods','plantas']:
  track('kingisepp/plaza/'+n+'.json',pasos/(n+'.json'))
 for n in ['recorridos','vereda']:track('kingisepp/'+n+'.json',pasos/(n+'.json'))
 for n in ['compatibilidad.json','equivalente.json','seleccion.json']:
  track('kingisepp/plaza/sector/'+n,compar/n)
 for n in ['sector.json','entrada.json','recibo.json',WRP,'nativo/output/'+WRP]:
  track('kingisepp/plaza/sector/intervencion/'+n,compar/'intervencion'/n)
 track('kingisepp/terreno/capas.json',piso/'capas.json')
 for n,q in read(piso/'capas.json')['capas'].items():track('suelo/'+WORLD+'/'+n,repo[n],q['despues'])
 mat=pk.T/'barniz1'
 nueva=read(mat/'materia.json')
 d=read(pk.Z/'piso1/materia.json')
 for n in ('src','paa','mat'):
  assert not d[n].keys()&nueva[n].keys()
  d[n].update(nueva[n])
 save(root/'materia.json',d)
 track('kingisepp/entorno/materia.json',root/'materia.json')
 track('kingisepp/plaza/materia.json',mat/'materia.json')
 for n,h in nueva['src'].items():track('kingisepp/texturas/'+n,mat/'texturas'/n,h)
 for n,h in nueva['paa'].items():track('material/'+PREFIJO+'/'+n+'.paa',mat/'materiales'/(n+'.paa'),h['paa'])
 previo=read(pk.PLAZA/'pieza.json');nuevo=read(lote/'pieza.json')
 assert nuevo['bin']==previo['bin']
 previos=previo['ficheros']
 previos.update(nuevo['ficheros'])
 join=dict(bin=nuevo['bin'],materia=sha(root/'materia.json'),ficheros=previos,origenes={'K03_K04':'kingisepp/plaza/pieza.json','C01_a_C08':'control/8b6e3bb4/kingisepp/entorno/pieza.json'})
 save(root/'pieza.json',join)
 track('kingisepp/entorno/pieza.json',root/'pieza.json')
 track('kingisepp/plaza/pieza.json',lote/'pieza.json')
 niveles=read(pk.E/'niveles.json')
 comprobado=read(pasos/'lods.json')
 for u in read(root/'registro_kingisepp.json'):
  k=u['ref']
  if k not in ADIC:continue
  name=PIEZAS[k]
  key=u['path']
  ctrl=comprobado[k]
  t=nuevo['ficheros'][name]
  assert t['odol']==u['sha']==ctrl['odol'] and t['mlod']==ctrl['mlod']
  track('mlod/'+key,lote/'project'/key,t['mlod'])
  track('odol/'+key,lote/'native/output'/Path(key).name,u['sha'])
  niveles['detalle'][k]=dict(nombre=name,odol=t['odol'],bytes=t['bytes'],version=56,niveles=ctrl['lods'])
 niveles['paa']+=len(nueva['paa'])
 assert niveles['paa']==16 and niveles['rvmat']==19
 save(root/'niveles.json',niveles)
 track('kingisepp/niveles.json',root/'niveles.json')
 assert all('/dz/'not in n for n in mods)
 return m,mods
