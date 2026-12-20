from comun import *
def evaluar():
 nuevo=D/'O1';prev=D/'N1'
 h1=np.load(nuevo/'altura_prueba.npy');h0=np.load(prev/'altura_prueba.npy')
 meta=read(nuevo/'bajos.json')
 assert meta['alturas']==code(h1.tobytes())and code(h0.tobytes())==read(prev/'wrp.json')['alturas']
 assert np.array_equal(h1,np.load(B/'hCostaO.npy'))
 assert np.sum(h0!=h1)==meta['nodos']==6
 from resumen_terreno import litoral_total,ola,angulos,Plano
 mira=D/'hCostaO_litoral.json';ciclos=D/'hCostaO_olas.json'
 v=read(prev/'ribera.json')
 with np.load(D/v['carpeta']/'salida.npz')as t:vasos=Plano(np.vstack([t['vista'],t['gravaV']]))
 if not mira.exists():save(mira,litoral_total(h1,vasos))
 if not ciclos.exists():save(ciclos,ola(h1))
 l=read(prev/'litoral.json');y=read(mira);o=read(ciclos)
 f=l['final'];antes=f['total'].copy();z=angulos('hCostaO')
 assert len(o)==len(f['niveles'])==5 and len(y['calidad'])==4
 for k in range(5):
  a=f['niveles'][k];b=o[k]
  assert a['nivel']==b['nivel']and b['codos'][2]<=a['cambios'][2]
  for j,(u,v)in enumerate(zip(a['componentes'],b['componentes'])):
   assert u[0]-v[0]==int(k==j==0),(a,b)
 libres=[a for a in y['picos']if a['giro']>60 and not a['lim']]
 print('Perfil',antes,z,'sin etiqueta',len(libres),flush=True)
 assert z[4]<=antes[4]-4
 f.update(total=z,frentes=y['calidad'],fuera_de_mascara=libres,niveles=[dict(nivel=a['nivel'],cambios=a['codos'],componentes=a['componentes'])for a in o])
 save(nuevo/'litoral.json',l)
if __name__=='__main__':evaluar()
