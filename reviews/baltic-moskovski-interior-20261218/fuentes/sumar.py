"""Composición de M01 sobre la entrega de tres localidades.
Conserva el orden original. Reubica un haya y su símbolo en la misma tesela."""
from sector import *
def simbolos(d,grupo):
 otros,ob=ens.separa(d,grupo)
 i=0
 while i<len(otros):
  k,oid=struct.unpack_from('<II',otros,i)
  assert k in (3,4,20,35,40),(k,oid,len(otros),i,otros[i:i+48].hex())
  n={35:33,40:16}.get(k,44)
  rec=otros[i:i+n]
  assert oid in grupo['ids'] and len(rec)==n,(k,oid)
  if k==40:
   row,=grupo[grupo['ids']==oid]
   assert rec[8:]==row['matrix'][9::2].tobytes()
  ob[rec]+=1
  i+=n
 assert sum(len(s)*n for s,n in ob.items())==len(d)
 return ob
def traslado(esc):
 t,=esc['traslados']
 assert t['id']==haya.HAYA and t['antes'][:9]==t['despues'][:9] and t['antes'][9:]!=t['despues'][9:]
 src,dst=[haya.simbolo(t[k])for k in ('antes','despues')]
 assert src.hex()==t['icono_original'] and dst.hex()==t['icono_repuesto']
 return t,src,dst
def comparar(a,b,c,esc):
 j=int(ens.inversa[CEL])
 radio=ens.expandir(esc['toca'],3)
 assert esc['toca']==[CEL]and len(esc['nuevos'])==1
 m01=esc['nuevos'][0];oid=m01['id']
 assert b.n[b.grupo(j)[b.grupo(j)['ids']==oid]['model'][0]]==MODEL
 icon=bytes(b.trozo(j)[:44])
 assert struct.unpack_from('<II',icon)==(3,oid)
 q=xy(np.frombuffer(icon,offset=8,count=8,dtype='<f4').reshape(4,2))
 assert np.max(np.abs(q[:,0]))<=21 and np.max(np.abs(q[:,1]))<=9 and min(np.ptp(q,axis=0))>=15.8,q
 print('símbolo',q.round(3),flush=True)
 t,src,dst=traslado(esc)
 types=Counter();reordenados=0
 for i in np.flatnonzero(radio[ens.orden]):
  base,nuevo,previo=[simbolos(t.trozo(i),t.grupo(i))for t in [a,b,c]]
  assert base==previo,(i,base-previo,previo-base)
  esperado=base.copy()
  if i==j:
   assert base[src]==1 and base[dst]==0 and nuevo[src]==0 and nuevo[dst]==1
   esperado-=Counter([src]);esperado+=Counter([dst,icon])
  assert nuevo==esperado,(i,nuevo-esperado,esperado-nuevo)
  assert set(a.grupo(i)['ids'])==set(c.grupo(i)['ids'])
  assert set(b.grupo(i)['ids'])==set(a.grupo(i)['ids'])|({oid}if i==j else set())
  if c.trozo(i)!=a.trozo(i):reordenados+=1
  for s,n in base.items():types[struct.unpack_from('<I',s)[0]]+=n
 assert a.imagen()==c.imagen()==b.imagen()and a.s['subdivision']==c.s['subdivision']==b.s['subdivision']
 assert np.array_equal(a.h,b.h)and np.array_equal(a.h,c.h)
 assert np.array_equal(c.per,b.per) and np.array_equal(b.s['tiles'][1],c.s['tiles'][1])
 assert np.array_equal(np.array(c.s['peaks']),np.array(b.s['peaks']))
 x,y,z=[t.s['tiles'][0].ravel()for t in (a,b,c)]
 cambia=y!=z
 assert not np.any(cambia&~ens.expandir([CEL],1))and np.array_equal(x[cambia],z[cambia])
 primary=np.where(cambia,y,x).reshape(256,256)
 assert len(b.obj)==len(c.obj)+1
 print('Anotaciones',types,'en nuevo',len(icon),'reordenadas en testigo',reordenados,flush=True)
 audit=dict(huella=q,bytes=len(icon),nuevos=1,tipo=3,id=oid,entorno=49,tipos_previos=types,permutaciones_en_testigo=reordenados)
 return primary,icon,audit
def ensamblar(root):
 a,b,c=[ens.Mundo(p)for p in (ORIGINAL,root/'nativo/output'/WRP,T/'testigo/nativo/output'/WRP)]
 assert code(a.buf)==BASE['mundo']
 assert code(c.buf)==read(T/'testigo/recibo.json')['salida']and code(b.buf)==read(root/'recibo.json')['salida']
 esc=read(root/'sector.json');m01=esc['nuevos'][0];oid=m01['id']
 primary,icon,audit=comparar(a,b,c,esc)
 ns,cat=ens.nombres_finales(a,b,esc)
 cs=ens.clase_final(a,b,c,esc)
 assert ns==a.n+[MODEL] and len(cs)==len(a.atributos)+1 and cs[-1][0:2]==(CLASS,MODEL)
 j=int(ens.inversa[CEL]);k=int(a.limmap[j])
 # El único símbolo nuevo está al comienzo de la misma tesela en la compilación nativa.
 t,src,dst=traslado(esc)
 original=bytes(a.mapa)
 assert original.count(src)==1 and original.count(dst)==0 and bytes(a.trozo(j)).count(src)==1
 ks=original.index(src);assert k<=ks<int(a.limmap[j+1])
 mapa=original[:k]+icon+original[k:ks]+dst+original[ks+len(src):]
 audit.update(traslados=1,tipo_movido=0,id_movido=haya.HAYA)
 anterior,=np.nonzero(a.obj['ids']==haya.HAYA)
 assert len(anterior)==1
 ih=int(anterior[0])
 row=a.obj[ih];mod=b.grupo(j)[b.grupo(j)['ids']==haya.HAYA]
 assert len(mod)==1 and a.n[row['model']]==b.n[mod['model'][0]]==t['path']
 assert row['shape']==mod[0]['shape']and row['reserved']==mod[0]['reserved']
 assert np.array_equal(row['matrix'],t['antes']) and np.array_equal(mod[0]['matrix'],t['despues'])
 p,=np.nonzero(b.grupo(j)['ids']==oid)
 assert len(p)==1
 ins=int(a.limobj[j]+p.item())
 ob=b.grupo(j)[p].copy()
 assert np.array_equal(ob['matrix'][0],m01['matrix'])and ob['shape'][0]==2 and ob['reserved'][0]==0
 ob['model']=len(a.n)
 assert len(ob.tobytes())==64 and a.obj['ids'].max()+1==oid
 nobj=np.diff(a.limobj);nobj[j]+=1;nmap=np.diff(a.limmap);nmap[j]+=len(icon)
 sec=a.secciones.copy()
 if not np.array_equal(primary,a.s['tiles'][0]):sec['first']=ens.arbol(primary)
 data=bytearray(b''.join(sec.values()))
 data+=cat+ens.u32(len(cs))+b''.join(x[-1]for x in cs)
 data+=ens.offsets(nobj*64)+ens.offsets(nmap)+ens.bloque(a.s['persistent'])+ens.bloque(a.s['subdivision'])
 data+=ens.u32(oid)+ens.u32(len(a.carretera))+a.carretera
 off=len(data)
 data.extend(memoryview(a.obj[:ins]).cast('B'));data+=ob.tobytes()
 data.extend(memoryview(a.obj[ins:]).cast('B'))
 # Sustituir solo XYZ (tres float32) en el mismo registro de 64 bytes.
 kd=ih+int(ins<=ih)
 assert a.obj.dtype.fields['matrix'][1]==8
 ixyz=off+64*kd+8+9*4
 assert data[ixyz:ixyz+12]==row['matrix'][9:].tobytes()
 data[ixyz:ixyz+12]=mod['matrix'][0][9:].tobytes()
 data+=mapa
 print('relectura WRP',len(data),'alta',ins,'registro',oid,flush=True)
 f=put(root/'final'/WRP,data)
 w=ens.Mundo(f)
 assert code(w.buf)==code(data);del data
 assert w.s['offset']==off and w.n==ns and w.atributos==cs and w.s['max_id']==oid
 # Comparar TODAS las filas restantes byte por byte y verificar aparte
 # el único pie movido, sin presuponer el orden de Binarize.
 prev=0;nxt=0
 for ie in sorted([ins,kd]):
  fin=prev+ie-nxt
  assert np.array_equal(w.obj[nxt:ie],a.obj[prev:fin])
  if ie==kd:
   assert fin==ih
   x=w.obj[ie];assert x.tobytes()[:44]==row.tobytes()[:44] and x.tobytes()[56:]==row.tobytes()[56:]
   assert np.array_equal(x['matrix'],t['despues'])
  prev=fin+int(ie==kd);nxt=ie+1
 assert np.array_equal(w.obj[nxt:],a.obj[prev:])
 assert np.array_equal(w.obj[ins],ob[0])and w.obj.size==a.obj.size+1 and int((w.obj['ids']==oid).sum())==1
 assert w.mapa[k:k+44]==icon and w.mapa[ks+44:ks+60]==dst
 assert bytes(w.mapa[:k])+bytes(w.mapa[k+44:ks+44])+src+bytes(w.mapa[ks+60:])==original
 assert np.array_equal(np.diff(w.limmap),nmap)and np.array_equal(np.diff(w.limobj),nobj)
 assert w.carretera==a.carretera and np.array_equal(w.h,a.h)
 assert all(v==w.secciones[m]for m,v in a.secciones.items()if m!='first')
 assert np.array_equal(w.s['tiles'][0],primary)and np.array_equal(w.s['tiles'][1],a.s['tiles'][1])
 assert w.s['subdivision']==a.s['subdivision']and w.s['persistent']==a.s['persistent']and w.s['materials']==a.s['materials']
 roads=vv.roadnet.parse(w.buf[w.ini:off],(256,256,2048,2048,48.),time.monotonic()+120.)
 vv.roadnet.verify_serialized(roads,w.buf[w.ini:off])
 assert w.ini+roads['road_start']==w.pr
 reg=dict(m01,matrix=ob[0]['matrix'],modelo=int(ob[0]['model']),indice=ins,clase=cs[-1][:5],solar=LOT,traslado=t)
 save(root/'registro.json',reg)
 meta=dict(base=code(a.buf),wrp=code(w.buf),bytes=len(w.buf),offset=off,objetos=len(w.obj),altas=1,vegetacion=BASE['terreno']['vegetacion'],xyz=1,movidos=1,nodos=0,alturas=code(w.h.tobytes()),catalogo=len(ns),inventario=ens.inventario(ns),clases=len(cs),clases_nuevas=1,vias=len(roads['roads']),red=code(w.carretera),simbolos=dict(antes=code(a.mapa),despues=code(w.mapa),**audit),teselas=esc['toca'],exteriores=65535,banderas=dict(local=np.where(primary.ravel()!=a.s['tiles'][0].ravel())[0].tolist(),persistente=0),testigo=code(c.buf),zona=code(b.buf))
 print('WRP',meta['wrp'],meta['objetos'],meta['clases'],meta['banderas'],flush=True)
 return save(root/'wrp.json',meta)
if __name__=='__main__':ensamblar(T/sys.argv[1])
