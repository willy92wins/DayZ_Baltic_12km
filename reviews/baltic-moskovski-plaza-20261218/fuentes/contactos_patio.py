from motivos import *
def campos():
 root=Z/'campos_03'
 root.mkdir(exist_ok=True,parents=True)
 t0=time.monotonic();g=planta()
 for n,fun in [('borde',lambda:campo(g['losa'])),('calzada',lambda:campo(g['rodada'])),('paso',rodadas),('zonas',sombra_apoyos)]:
  a=fun()
  np.save(root/(n+'.npy'),a.astype('float16'),allow_pickle=False)
  print(n,round(time.monotonic()-t0,1),round(float(a.mean()),3),flush=True)
 pin={k:sha(R/'fuentes'/k)for k in ('motivos.py','trazado.py','contactos_patio.py')}
 (root/'control.json').write_bytes(enc(pin))
if __name__=='__main__':campos()
