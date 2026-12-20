from iconos import *
def u32(i):return struct.pack('<I',int(i))
def arbol(arr):
 n=arr.dtype.itemsize
 lx,ly={1:(2,2),2:(2,1),4:(1,1)}[n]
 assert arr.shape==(256,256) and arr.dtype==np.dtype('<u%d'%n)
 t=np.zeros((ly*256,lx*256),arr.dtype)
 t[:256,:256]=arr
 v=t.reshape(256,ly,256,lx).transpose(0,2,1,3).copy().reshape(256,256,-1).view('<u4').reshape(256,256)
 def armar(a):
  if a.size==1 or (a==a[0,0]).all():return 0,u32(a[0,0])
  if a.size==16:return 1,b'\0\0'+a.tobytes()
  d=len(a)//4
  mask=0;out=bytearray()
  for i,s in enumerate(a.reshape(4,d,4,d).transpose(0,2,1,3).reshape(16,d,d)):
   flag,b=armar(s)
   mask|=flag<<i;out+=b
  return 1,struct.pack('<H',mask)+out
 flag,a=armar(v)
 res=bytes([flag])+a
 r=vv.Reader(res,time.monotonic()+10)
 assert np.array_equal(r.tree(n,256,256),arr)and r.pos==len(res)
 return res
def modelo_net(n):
 return n.replace('/','\\').encode('ascii')+b'\0'
def bloque(b):
 d=lzokay.compress(b)
 assert lzokay.decompress(d,len(b))==b
 return d
def nombres_finales(a,b,esc):
 r=vv.Reader(a.tabla,time.monotonic()+15)
 for i in range(r.u32()):r.string();r.take('<B')
 i=r.pos
 assert vv.model_names(r)==a.n and r.pos==len(a.tabla)
 setbase=set(a.n)
 nuevos=[n for n in b.n if n not in setbase]
 assert set(nuevos)==set(q['path']for q in esc['nuevos'])-setbase
 # Conservar también los bytes originales de las rutas anteriores.
 ns=a.n+nuevos
 tabla=a.tabla[:i]+u32(len(ns))+a.tabla[i+4:]+b''.join(map(modelo_net,nuevos))
 vv.LARGE_MODEL_INVENTORIES.setdefault(len(ns),inventario(ns))
 r=vv.Reader(tabla,time.monotonic()+15);r.pos=i
 assert vv.model_names(r)==ns and r.pos==len(tabla)
 return ns,tabla
def clase_final(a,b,c,esc):
 prev=set(c.atributos)
 assert prev<=set(a.atributos)and prev<=set(b.atributos)
 nuevas=[n for n in b.atributos if n not in prev]
 reg={(q['id']%0x400000):q for q in esc['nuevos']}
 assert len(reg)==len(esc['nuevos'])
 for nombre,path,xyz,i,k,raw in nuevas:
  q=reg[i%0x400000]
  assert path==q['path']and nombre.lower().startswith('land_')
  d=matriz(xyz)-q['matrix'][9:]
  assert (d[::2]==0.).all() and abs(d[1])<(.02 if q['uso']=='barca'else .00005)
 assert len(set(q[3:5]for q in nuevas))==len(nuevas)
 assert not set(q[3:5]for q in nuevas)&set(q[3:5]for q in a.atributos)
 return a.atributos+nuevas
def offsets(lens):
 pos=np.r_[0,np.cumsum(lens,dtype=np.int64)]
 assert np.all(lens>=0)and pos[-1]<2**32
 return arbol(pos[:-1].astype('<u4')[inversa].reshape(256,256))+u32(pos[-1])
def objetos(a,b,c,esc,e,ns):
 cambiado=expandir(esc['toca'],0)[orden]
 la=np.diff(a.limobj);lb=np.diff(b.limobj)
 toma=np.flatnonzero(cambiado)
 ia=np.repeat(cambiado,la)
 ib=np.repeat(cambiado,lb)
 assert len(b.obj)==len(c.obj)+len(esc['nuevos'])
 js=np.where(cambiado,lb,la)
 mezcla=np.repeat(cambiado,js)
 df=np.empty(js.sum(),dtype=vv.DTYPE)
 df[~mezcla]=a.obj[~ia]
 # Originales inmutables, excepto por la posición aprobada de cada planta. Usar el orden e índices de Binarize.
 antiguas={int(r['ids']):r for r in a.obj[ia]}
 assert set(e)<=set(antiguas)
 mod=b.obj[ib].copy()
 ids={int(i):j for j,i in enumerate(mod['ids'])}
 assert set(ids)==set(antiguas)|{q['id']for q in esc['nuevos']}and len(ids)==len(mod)
 numeros={n:i for i,n in enumerate(ns)}
 mod['model']=np.array([numeros[n]for n in b.n])[mod['model']]
 for i,t in antiguas.items():
  r=e.get(i,t)
  u=mod[ids[i]]
  assert u['model']==r['model'] and u['shape']==r['shape']==2 and u['reserved']==r['reserved']==0
  assert np.max(abs(r['matrix']-u['matrix']))<.00005 and np.array_equal(r['matrix'][9::2],u['matrix'][9::2])
  mod[ids[i]]=r
 df[mezcla]=mod
 assert df.size==len(a.obj)+len(esc['nuevos'])
 mapa=np.where(cambiado,np.diff(b.limmap),np.diff(a.limmap))
 salida=bytearray()
 pos=0
 for j in toma:
  salida.extend(a.mapa[pos:a.limmap[j]])
  salida.extend(b.trozo(j));pos=a.limmap[j+1]
 salida.extend(a.mapa[pos:])
 assert len(salida)==mapa.sum()
 return df,salida,offsets(js*64)+offsets(mapa)
def cumbres(a,b,c,esc):
 va,vb,vc=[set(map(tuple,w.s['peaks']))for w in (a,b,c)]
 resta=vc-vb;agrega=vb-vc
 cerca=expandir(esc['toca'],2)
 assert all(cerca[int(p//48)+256*int(r//48)]for p,q,r in resta|agrega)
 total=(va-resta)|agrega
 xs=sorted(total,key=lambda p:(-float(p[1]),float(p[0]),float(p[2])))
 return u32(len(xs))+np.array(xs,dtype='<f4').tobytes()
def permuta_exterior(b,c,j):
 # Se exige el mismo tipo, ID, modelo, matriz binaria y posición para todos los puntos.
 # La salida siempre conserva los dos bloques completos de la base en el exterior.
 rb=b.grupo(j);rc=c.grupo(j)
 def contenido(rows,names):
  return Counter((int(r['ids']),names[r['model']],int(r['shape']),int(r['reserved']),r['matrix'].tobytes())for r in rows)
 if contenido(rb,b.n)!=contenido(rc,c.n):return False
 izquierda=bytes(c.trozo(j));derecha=bytes(b.trozo(j))
 for rows in (rb,rc):
  o=np.argsort(rows['ids']);ids=rows['ids'][o]
  if not vv.equivalent_point_order(izquierda,derecha,rows,o,ids):return False
  if len(izquierda)!=len(rows)*16:return False
  t1,p1=separa(izquierda,rows);t2,p2=separa(derecha,rows)
  if t1 or t2 or p1!=p2 or len(p1)!=len(rows):return False
 return True
def base(root):
 a,b,e,esc=lectura(root)
 c=mundo_base(root)
 assert code(c.buf)==read(root/'testigo/recibo.json')['salida']and code(b.buf)==read(root/'recibo.json')['salida']
 assert np.array_equal(a.h,c.h)
 diff,mal,fuera=comparar(a,b,c,esc)
 assert all(permuta_exterior(b,c,j)for j in fuera),fuera
 assert np.array_equal(b.s['tiles'][1],c.s['tiles'][1])
 assert np.array_equal(a.per[b.per!=c.per],c.per[b.per!=c.per])
 assert set(c.atributos).issubset(a.atributos)
 assert a.imagen()==b.imagen()==c.imagen()and a.s['subdivision']==c.s['subdivision']
 assert len(c.obj)+len(esc['nuevos'])==len(b.obj)
 ant=expandir(esc['toca'],3)
 x=np.flatnonzero(ant[orden])
 assert all(set(a.grupo(j)['ids'])==set(c.grupo(j)['ids'])for j in x)
 assert np.array_equal(vv.Reader(a.secciones['materials'],time.monotonic()+15).tree(2,256,256),vv.Reader(b.secciones['materials'],time.monotonic()+15).tree(2,256,256))
 return a,b,e,esc,c,diff,mal
def validar_simbolos(a,b,c,esc):
 mascara=expandir(esc['toca'],0)
 radio=expandir(esc['toca'],3)
 iguales=0;permutados=0;orden_local=[]
 for j in np.flatnonzero(radio[orden]):
  if a.trozo(j)==c.trozo(j):iguales+=1
  else:
   t1,p1=separa(a.trozo(j),a.grupo(j));t2,p2=separa(c.trozo(j),c.grupo(j))
   assert p1==p2
   if t1!=t2:
    assert len(t1)==len(t2) and len(t1)%33==0
    def vias(t):
     v=[t[i:i+33]for i in range(0,len(t),33)]
     assert all(x[:4]==u32(35) and struct.unpack_from('<I',x,4)[0]in a.grupo(j)['ids']for x in v)
     return Counter(v)
    assert vias(t1)==vias(t2)
   permutados+=1
  if not mascara[orden[j]]and b.trozo(j)!=c.trozo(j):
   assert permuta_exterior(b,c,j)
   orden_local.append(int(orden[j]))
 return dict(iguales=iguales,permutados=permutados,reorden_en_compilado_local=orden_local,cambios_exteriores=0)
def ensamblar(root,destino=None):
 destino=root if destino is None else Path(destino)
 a,b,e,esc,c,diff,mal=base(root)
 assert all(np.array_equal(w.s['tiles'][1],v.s['tiles'][1])for w,v in [(c,b)])
 confirmacion=validar_simbolos(a,b,c,esc)
 print('conformidad de símbolos',confirmacion,flush=True)
 ns,cat=nombres_finales(a,b,esc)
 cs=clase_final(a,b,c,esc)
 df,mapa,arboles=objetos(a,b,c,esc,e,ns)
 sec=a.secciones.copy()
 sec['first']=arbol(diff['primary']);sec['height']=b.secciones['height']
 sec['peaks']=cumbres(a,b,c,esc)
 data=bytearray(b''.join(sec.values()))
 data+=cat+u32(len(cs))+b''.join(c[-1]for c in cs)
 data+=arboles+bloque(diff['persistent'].tobytes())+bloque(a.s['subdivision'])
 data+=u32(df['ids'].max())+u32(len(a.carretera))+a.carretera
 off=len(data)
 data.extend(memoryview(df).cast('B'));data+=mapa
 print('salida',len(data),'objetos',len(df),'catálogo',len(ns),'clases',len(cs),'iconos',len(mapa),'inicio',off,flush=True)
 f=put(destino/'final/baltic_trial.wrp',data)
 w=Mundo(f)
 assert code(w.buf)==code(data);del data
 assert w.s['offset']==off and np.array_equal(w.obj,df)and w.n==ns and w.atributos==cs
 assert w.s['max_id']==int(df['ids'].max())and w.carretera==a.carretera
 assert w.s['materials']==a.s['materials']and w.s['subdivision']==a.s['subdivision']
 assert np.array_equal(w.h,b.h)and np.array_equal(w.s['tiles'][0],diff['primary'])
 assert np.array_equal(w.s['tiles'][1],a.s['tiles'][1])and np.array_equal(w.per,diff['persistent'].ravel())
 assert np.array_equal(w.secciones['image'],a.secciones['image'])
 roads=vv.roadnet.parse(w.buf[w.ini:off],(256,256,2048,2048,48.),time.monotonic()+70.)
 vv.roadnet.verify_serialized(roads,w.buf[w.ini:off])
 assert w.ini+roads['road_start']==w.pr
 print('relectura nativa completa, vías',len(roads['roads']),flush=True)
 ids=np.argsort(w.obj['ids']);idss=w.obj['ids'][ids]
 assert idss[0]>0 and np.all(idss[1:]>idss[:-1])
 end=len(a.obj)
 idx=ids[:end]
 assert np.array_equal(np.sort(a.obj['ids']),idss[:end])
 index=np.argsort(a.obj['ids'])
 iguales=w.obj[idx]==a.obj[index]
 assert set(map(int,idss[:end][~iguales]))==set(e)
 for j in idx[~iguales]:assert e[w.obj[j]['ids']]==w.obj[j]
 traducidos={}
 for q,u in zip(esc['nuevos'],w.obj[ids[end:]],strict=True):
  assert q['id']==u['ids'] and w.n[u['model']]==q['path'] and np.max(np.abs(u['matrix']-q['matrix']))<.00005
  assert q['ref']not in traducidos
  traducidos[q['ref']]=dict(q,matrix=u['matrix'],modelo=int(u['model']))
 save(destino/'registro.json',traducidos)
 mask=expandir(esc['toca'],0)
 for j,t in enumerate(orden):
  r=b if mask[t]else a
  assert w.trozo(j)==r.trozo(j)
  if r is b:assert np.array_equal(w.grupo(j)['ids'],b.grupo(j)['ids'])
  else:assert w.grupo(j).tobytes()==a.grupo(j).tobytes()
 mov=sum(int(np.sum(np.load(D0/('traslado'+k+'.npz'))['traslado']))for k in 'MBU')
 meta=dict(base=PINW,wrp=code(w.buf),bytes=len(w.buf),offset=off,objetos=len(w.obj),altas=len(esc['nuevos']),vegetacion=BASE['terreno']['vegetacion']+sum(x['uso']=='verde'for x in esc['nuevos']),xyz=len(e),solo_vertical=len(e)-mov,movidos=mov,nodos=int((b.h!=a.h).sum()),alturas=code(w.h.tobytes()),catalogo=len(ns),inventario=inventario(ns),clases=len(cs),clases_nuevas=len(cs)-len(a.atributos),vias=len(roads['roads']),red=code(w.carretera),simbolos=dict(antes=code(a.mapa),despues=code(w.mapa),**confirmacion),teselas=esc['toca'],exteriores=int((~mask).sum()),banderas=dict(local=int((a.s['tiles'][0]!=w.s['tiles'][0]).sum()),persistente=int((a.per!=w.per).sum())),testigo=code(c.buf),zona=code(b.buf))
 print('MUNDO',meta['wrp'],mov,meta['solo_vertical'],meta['nodos'],flush=True)
 return save(destino/'wrp.json',meta)
if __name__=='__main__':ensamblar(TALLER/sys.argv[1])
