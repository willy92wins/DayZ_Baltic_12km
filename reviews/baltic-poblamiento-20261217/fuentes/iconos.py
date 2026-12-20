from diferencia import *
def separa(data,grupo):
 # Las anotaciones de vía pueden tener tamaño impar. Localizar por firma del objeto dentro de su tesela.
 data=bytes(data)
 piezas=[];otros=bytearray();ultimo=0
 for o in grupo:
  i=struct.pack('<Iff',int(o['ids']),*o['matrix'][9::2])
  x=data.find(i)
  if x>=4 and struct.unpack_from('<I',data,x-4)[0]in (0,1,2,22):
   assert data.find(i,x+1)==-1
   piezas.append(x-4)
 for p in sorted(piezas):
  assert p>=ultimo
  otros.extend(data[ultimo:p]);ultimo=p+16
 otros.extend(data[ultimo:])
 return bytes(otros),Counter(data[p:p+16] for p in piezas)
def explorar(a,b,c,esc):
 mascara=expandir(esc['toca'],0)
 radio=expandir(esc['toca'],3)
 falla=0;bad=0;cont=0
 for j in np.flatnonzero(radio[orden]):
  if a.trozo(j)==c.trozo(j):continue
  t1,p1=separa(a.trozo(j),a.grupo(j));t2,p2=separa(c.trozo(j),c.grupo(j))
  if t1==t2 and p1==p2:cont+=1;continue
  if p1!=p2:bad+=1
  if falla<6:
   print(orden[j],len(t1),len(t2),len(p1),len(p2),p1==p2)
   print(t1[:65].hex());print(t2[:65].hex())
  falla+=1
 print('puntos',cont,'otros',falla,'puntos dispares',bad)
if __name__=='__main__':
 root=TALLER/sys.argv[1]
 a,b,e,esc=lectura(root)
 explorar(a,b,mundo_base(root),esc)
