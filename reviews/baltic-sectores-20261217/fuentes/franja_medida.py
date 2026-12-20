from comun import *
def evaluar():
 out=D/'llanura/final';nuevo=D/'N1';nuevo.mkdir(exist_ok=True)
 src=out/'propuesta.npy'
 assert src.exists()
 h1=np.load(src);h0=np.load(D/'M1/altura_prueba.npy');meta=read(out/'cambios.json')
 assert meta['wn']==code(h1.tobytes())and meta['wm']==code(h0.tobytes())
 assert np.sum(h0!=h1)==meta['nodos']==185
 put(nuevo/'altura_prueba.npy',src.read_bytes())
 put(B/'hCostaN.npy',src.read_bytes())
 from resumen_terreno import litoral_total,ola,angulos,Plano
 mira=D/'hCostaN_litoral.json';ciclos=D/'hCostaN_olas.json'
 v=read(D/'M1/ribera.json')
 with np.load(D/v['carpeta']/'salida.npz')as t:vasos=Plano(np.vstack([t['vista'],t['gravaV']]))
 if not mira.exists():save(mira,litoral_total(h1,vasos))
 if not ciclos.exists():save(ciclos,ola(h1))
 l=read(D/'M1/litoral.json');y=read(mira);o=read(ciclos)
 f=l['final'];antes=f['total'].copy();z=angulos('hCostaN')
 assert len(o)==len(f['niveles'])==5 and len(y['calidad'])==4
 for k in range(5):
  a=f['niveles'][k];b=o[k]
  assert a['nivel']==b['nivel']and b['codos'][2]<=a['cambios'][2]
  for u,j in zip(a['componentes'],b['componentes']):assert u[0]==j[0],(a,b)
 assert z[4]<antes[4] and z[2]<antes[2] and z[3]<antes[3]
 libres=[a for a in y['picos']if a['giro']>60 and not a['lim']]
 print('Perfil',antes,z,'sin etiqueta',len(libres),flush=True)
 f.update(total=z,frentes=y['calidad'],fuera_de_mascara=libres,niveles=[dict(nivel=a['nivel'],cambios=a['codos'],componentes=a['componentes'])for a in o])
 save(nuevo/'litoral.json',l)
if __name__=='__main__':evaluar()
