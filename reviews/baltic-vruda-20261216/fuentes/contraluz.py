from luz import *
def medir(p):
 a=image(p)
 # La junta antigua atravesaba el lateral derecho en la sombra del abeto.
 # Medir en bandas de ambos lados y localizar cambios verticales sostenidos.
 z=window(a,[1180,237,1570,473])
 b=z.mean(axis=0)
 def diff(r):
  l=np.stack([r[:,i:i+14].mean(axis=1) for i in range(0,r.shape[1]-14)])
  g=np.linalg.norm(l[17:]-l[:-17],axis=2)
  return g
 c=diff(z)
 u=np.median(c,axis=1)
 front=np.argmax(u[143:192])+143
 bands=np.stack([np.median(c[:,j:j+38],axis=1)for j in range(0,c.shape[1]-35,38)])
 peaks=(np.argmax(bands[:,143:192],axis=1)+143).astype(int)
 def f(v):return round(float(v),3)
 return dict(sha=sha(p),x_max=int(front+1195),max_en_banda=f(u[front]),mediana_en_banda=f(np.median(u[143:192])),posicion_por_franja=(peaks+1195).tolist(),maximo_por_franja=[f(bands[j,h])for j,h in enumerate(peaks)],tono_izq=[f(t)for t in b[137:175].mean(0)],tono_der=[f(t)for t in b[199:237].mean(0)],distancia_color=f(np.linalg.norm(b[199:237].mean(0)-b[137:175].mean(0))))
def main0():
 q=read(old/'indice.json')
 pic={'archivo':old/next(h['frames'][0]['file']for h in q['items']if h['id']=='VR2')}
 for tag in ['I','J']:
  v,_=source(tag)
  pic[tag]=Path(v['VR2']['path'])
 result={k:medir(t)for k,t in pic.items()}
 put(D/'J/junta_color.json',enc(result))
 for k,v in result.items():print(k,v)
if __name__=='__main__':main0()
