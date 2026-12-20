from contacto import *
def local():
 d=read('desfases.json')
 items=d['localizaciones'];g=np.load('nuevo.npy')
 # Inspect wider disks surrounding historical transects. A neighbouring puddle cannot establish continuity.
 i,j=np.mgrid[-40:41,-40:41]
 ok=(i*i+j*j<=1600)
 offsets=np.column_stack([i[ok],j[ok]])*1.5
 base=np.array([[p['x'],p['z']] for p in items])
 pts=(base[:,None,:]+offsets[None,:,:])
 flat=pts.reshape(-1,2)
 water=lamina(np.load('laminas.npy',mmap_mode='r'),flat).reshape(pts.shape[:2])
 gravel=lamina(np.load('lechos.npy',mmap_mode='r'),flat).reshape(pts.shape[:2])
 x,z=pts.transpose(2,0,1)
 air=np.maximum(suelo(g,x,z),gravel)
 wet=np.maximum(.75,water)>air+.001
 dist=np.linalg.norm(offsets,axis=1)
 ix=np.where(wet,dist,1.e5).argmin(axis=1)
 for k,t in enumerate(items):
  p=ix[k]
  t['agua_60m']=bool(wet[k].any())
  t['distancia_incl_mar']=round(float(dist[p]),1)if t['agua_60m']else None
  t['referencia']='local' if water[k,p]>0 and t['agua_60m']else 'marea 0,75' if t['agua_60m']else 'no localizada'
  t['punto_mojado']=pts[k,p].round(1).tolist() if t['agua_60m'] else None
 d['entorno']={str(radius):sum(t['agua_60m']and t['distancia_incl_mar']<=radius for t in items)for radius in [10,15,20,25,30,40,60]}
 d['solo_grava']=sum('grava'in t['limite'] for t in items);d['protegidos']=sum(bool(t['limite']) for t in items)
 d['aclaracion']='Ejes históricos de diseño. Muestra horizontal cada 1,5 m en disco de 60 m. Superficie de contacto local, mar de referencia 0,75 m y grava. La proximidad por sí sola no acredita continuidad longitudinal.'
 print(d['entorno'],d['protegidos'])
 print([(q['cauce'],q['x'],q['z'])for q in items if not q['agua_60m']][:8])
 save('entorno.json',d)
if __name__=='__main__':local()
