"""Vincular cambios de objetos, símbolos cartográficos y clases a los dos WRP del control."""
from contraste_n import *
def iconos(a,b,c,esc):
 altos={r['id']for r in esc['nuevos']};viejos={r['id']for r in esc['cambios']}
 assert altos==set(range(int(a.obj['ids'].max())+1,int(a.obj['ids'].max())+1+len(altos)))
 assert len(viejos)==len(esc['cambios']) and set(b.obj['ids'])==set(c.obj['ids'])|altos
 assert a.imagen()==c.imagen()==b.imagen()and a.s['subdivision']==c.s['subdivision']==b.s['subdivision']
 assert np.array_equal(b.s['tiles'][1],c.s['tiles'][1])
 for w in [b,c]:
  assert np.array_equal(q.vv.Reader(w.secciones['materials'],time.monotonic()+15).tree(2,256,256),q.vv.Reader(a.secciones['materials'],time.monotonic()+15).tree(2,256,256))
 radio=ens.expandir(esc['toca'],esc['radio'])
 conservados={}
 # Preservar el símbolo de la estación si ambas pasadas repiten la misma diferencia de color.
 j=59162
 if radio[ens.orden[j]]:
  ma,s0=mu.icono_estacion(a);mb,s1=mu.icono_estacion(b);mc,s2=mu.icono_estacion(c)
  assert np.array_equal(ma,mb)and np.array_equal(ma,mc) and s1==s2
  if s0!=s1:
   assert s0[:-4]==s1[:-4] and s0[-4:]==bytes([94,116,130,245]) and s1[-4:]==bytes([96,118,127,245])
   for w in [b,c]:
    arr=bytes(w.mapa);assert arr.count(s1)==1 and s0 not in arr
    w.mapa=memoryview(arr.replace(s1,s0))
   conservados[19402512]=dict(anterior=s0.hex(),local=s1.hex())
 salen=[];entran=[];ordenados=0
 for j in np.flatnonzero(radio[ens.orden]):
  base,testigo,actual=[simbolos(z.trozo(j),z.grupo(j))for z in [a,c,b]]
  assert base==testigo,(j,(base-testigo).most_common(1),(testigo-base).most_common(1))
  assert set(a.grupo(j)['ids'])==set(c.grupo(j)['ids'])
  if base==actual and a.trozo(j)!=b.trozo(j):ordenados+=1
  if ens.orden[j]not in esc['toca']:assert base==actual
  salen.extend(struct.unpack_from('<II',o)for o in (base-actual).elements())
  entran.extend(struct.unpack_from('<II',o)for o in (actual-base).elements())
 assert {uid for tipo,uid in salen}<=viejos
 assert Counter(salen)==Counter(v for v in entran if v[1]not in altos)
 adiciones=[(tipo,uid)for tipo,uid in entran if uid in altos]
 assert len(adiciones)==len(altos)and {uid for t,uid in adiciones}==altos
 return dict(nuevos=adiciones,conservados=conservados,entorno=int(radio.sum()),reubicados=len(salen),permutaciones_en_testigo=ordenados)

def clases(a,b,c,esc,otras):
 pre=set(c.atributos)
 assert pre<=set(a.atributos)
 bajas=pre-set(b.atributos);altas=[v for v in b.atributos if v not in pre]
 ref={d['id']%0x400000:d for d in esc['nuevos']+esc['cambios']}
 assert len(ref)==len(esc['nuevos'])+len(esc['cambios'])
 lista=a.atributos.copy();vistas=set();corr=[]
 antiguos={t[3]%0x400000:t for t in bajas}
 assert set(antiguos)=={d['id']%0x400000 for d in esc['cambios']if 'prevpath'in d}
 for u in altas:
  nombre,path,xyz,i,k,raw=u
  id0=i%0x400000;d=ref[id0]
  assert d['id']not in vistas and d['path']==path and nombre.lower().startswith('land_')
  assert np.array_equal(np.array(xyz)[::2],d['matrix'][9::2])
  dy=abs(xyz[1]-d['matrix'][10])
  if dy>=.00005:
   # Solo las fichas Land de las barcas inclinadas difieren en Y de la matriz. Verificar el registro completo
   # contra la segunda compilación. La matriz real se exige aparte en fusion_n con la tolerancia original.
   assert path.split('/')[-1] in ('boat_small1.p3d','boat_small2.p3d','boat_small3.p3d')and dy<.001 and u in otras,(nombre,d['ref'],dy)
   print('Cota Land',d['ref'],nombre,'diferencia mm',round(dy*1000.,5),flush=True)
  if 'clase'in d:assert nombre.lower()==d['clase'].lower(),(nombre,d['clase'])
  if id0 in antiguos:
   v=antiguos[id0];assert v[0].lower()==d['base'].lower()and v[1]==d['prevpath']and v[3:5]==u[3:5]
   assert np.max(abs(np.array(v[2])-d['antes'][9:]))<.00005
   lista[lista.index(v)]=u;corr.append((v[:-1],u[:-1]))
  else:lista.append(u)
  vistas.add(d['id'])
 assert len(corr)==len(antiguos)
 assert set(d['id']for d in ref.values()if 'tipo'in d)<=vistas
 assert len(set(q[3:5]for q in lista))==len(lista)
 assert set(lista)==(set(a.atributos)-bajas)|set(altas)
 return lista,corr
def banderas(root,a,b,c,esc,otro):
 x,y,z=[w.s['tiles'][0].ravel()for w in (a,b,c)]
 activo=y!=z
 adyacente=ens.expandir(esc['toca'],1)
 assert not np.any(activo&~adyacente)
 excepciones=np.flatnonzero(activo&(x!=z))
 notas=[]
 # Las marcas heredadas de la costa cambian con el tamaño de la ventana.
 # Sólo se incorpora una diferencia que es independiente del radio y de la marca anterior.
 ap,bp,cp,h=cargar(otro)
 otras=set(bp.atributos)-set(cp.atributos)
 assert all(esc[k]==h[k]for k in esc if k!='radio') and h['radio']<esc['radio']
 yy,zz=[w.s['tiles'][0].ravel()for w in (bp,cp)]
 assert np.array_equal(yy^zz,y^z)and np.array_equal(bp.per^cp.per,b.per^c.per)
 assert np.array_equal(bp.s['tiles'][1],cp.s['tiles'][1])and np.array_equal(bp.s['tiles'][1],b.s['tiles'][1])
 assert np.array_equal(bp.h,b.h)and np.array_equal(cp.h,c.h)
 assert set(b.atributos)-set(c.atributos)==otras
 for i in excepciones:
  antes,test,nuevo=map(int,(x[i],z[i],y[i]))
  delta=test^nuevo;original=antes^test
  assert not (delta&original),(int(i),hex(antes),hex(test),hex(nuevo))
  assert int(yy[i]^zz[i])==delta
  valor=antes^delta
  assert (valor^nuevo)==original and (valor^antes)==delta
  notas.append(dict(celda=int(i),anterior=antes,testigo=test,nativo=nuevo,actual=valor,delta=delta,antigua=original,radio=[h['radio'],esc['radio']],poblacion=[len(cp.obj),len(c.obj)],ejemplos=int((x==valor).sum())))
 print('Delta estable en',len(notas),'cuadrículas',flush=True)
 del ap,bp,cp
 out=x^(y^z);per=a.per^(b.per^c.per)
 assert np.array_equal(out[activo&(x==z)],y[activo&(x==z)])
 assert np.array_equal(out^x,y^z)and np.array_equal(a.per^per,b.per^c.per)
 assert not np.any((b.per!=c.per).ravel()&~adyacente)
 assert not np.any((b.per!=c.per)&(a.per!=c.per))
 return out.reshape(a.s['tiles'][0].shape),per,notas,otras
