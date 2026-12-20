"""Vinculación de previsualización, siempre desde la copia de DayZ que esté instalada en P:."""
import bpy,sys,struct,subprocess,os
from pathlib import Path
import numpy as np
def referencia(p,materiales):
 import collections
 fuente=Path(__file__).parent
 usados=sorted([(m['capa_dz'],m)for m in materiales if m.get('capa_dz')],key=lambda t:t[0])
 if not usados:raise ValueError('sin referencias locales')
 proc=subprocess.Popen([str(p),'-B','-X','utf8',str(fuente/'consulta_k.py'),*[k for k,m in usados]],cwd=fuente,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW)
 def recibir(n):
  b=proc.stdout.read(n)
  if len(b)!=n:raise RuntimeError('lectura incompleta de P:')
  return b
 try:
  for k,m in usados:
   nd=m.node_tree;uv=nd.nodes.new('ShaderNodeUVMap')
   uv.uv_map='UV DayZ';uv.location=(-1140,-128)
   for ch in ('color','relieve'):
    w,h=struct.unpack('<II',recibir(8))
    assert 4<=w<=4096 and 4<=h<=4096
    pin=recibir(32).hex()
    assert pin==m['huella_'+ch],(k,ch,pin)
    data=np.frombuffer(recibir(w*h*4),dtype=np.uint8).astype('f')
    data*=1./255.
    im=bpy.data.images.new('Juego · '+k+' · '+ch,width=w,height=h,alpha=False,float_buffer=False)
    im.colorspace_settings.name='Non-Color' if ch=='relieve'else'sRGB'
    im.pixels.foreach_set(data);im.update()
    assert abs(float(im.pixels[4])-data[4])<.009,(k,im.pixels[4],data[4])
    del data
    tx=nd.nodes['Muestra '+ch];tx.image=im
    nd.links.new(uv.outputs['UV'],tx.inputs['Vector'])
   bs=nd.nodes['Principled BSDF']
   rr=bs.inputs['Roughness']
   for link in list(rr.links):nd.links.remove(link)
   rr.default_value={'cinc':.51,'forja':.556,'terrazo':.573,'porton':.66,'tablon':.691,'fibrocemento':.785}.get(k,.811)
   bs.inputs['Metallic'].default_value={'cinc':.426,'forja':.454}.get(k,0.)
   nd.nodes.get('Normal Map').inputs['Strength'].default_value=.92
  assert proc.stdout.read(1)==b'' and proc.wait(timeout=45)==0
 finally:
  proc.stdout.close()
  if proc.poll()is None:proc.wait(timeout=60)
 print('Vinculación local, sin guardar imágenes externas:',len(usados),flush=True)
if __name__=='__main__':
 # Ejecutar después de abrir un editable, solo para previsualizar con P: montada.
 referencia(Path(os.environ.get('BALTIC_PYTHON',str(Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe'))),bpy.data.materials)
