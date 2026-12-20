from pathlib import Path
import json,os,base64,hashlib
from PIL import Image,ImageDraw,ImageFont
U=Path(os.environ['BALTIC_U'])
def read(f):return json.loads((U/(f+'.json')).read_bytes())
def visor():
 focus=read('detalle')
 zoom=[]
 for k,rio,keys,note in [
 ('B','Chiórnaya',[],'Se ensanchó el cauce y se suavizaron los escalones de la ribera norte. Los giros de más de 60° bajan del 25,5 % al 1,9 % de las muestras de esta orilla.'),
 ('A','Pliussa',[],'El recodo gana anchura y se suaviza la entrada. Se mantiene una pequeña bolsa lateral. Las raíces y la grava limitan el suavizado en el lado oeste.'),
 ('D','Orédezh',['O2','O3'],'Dos interrupciones separaban tres tramos. La nueva curva pasa entre las raíces y enlaza las cotas de los extremos.'),
 ('C','Tosna',['T1'],'La unión sigue la curva entre el tramo ancho y el estrecho. El segundo corte del río se ve en el perfil 44.'),
 ('E','Tigoda',['TI3'],'El cauce se estrecha al norte. La lámina llega hasta la siguiente pieza y se ha retirado el pico de tierra que desviaba el agua.'),
 ('F','Lyuta',['L3','L2','L1'],'Se enlazaron cuatro tramos respetando las entradas de grava. El lecho original conserva parte de sus giros en ángulo recto.')]:
  zoom.append(dict(n=k,rio=rio,nota=note,marca='Detalle',cortes=keys,ventana=focus[k],tramos=[]))
 atlas=dict(items=zoom+read('zonas'),images={},cortes=read('uniones'),pts=read('puntos'))
 for s in atlas['items']:
  s['images']=[]
  for i in [0,1]:
   b=(U/'mapas'/f"{s['n']}-{i}.webp").read_bytes()
   key=hashlib.sha256(b).hexdigest()[:16]
   atlas['images'][key]='data:image/webp;base64,'+base64.b64encode(b).decode()
   s['images'].append(key)
 path=U/'Baltic-Riberas.html'
 path.write_text((U/'base_atlas.html').read_text(encoding='utf8').replace('__DATA__',json.dumps(atlas,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')),encoding='utf8')
 print(len(atlas['images']),path.stat().st_size)
def sheet():
 green='#123e37';muted='#49665b';plain='#faf9f2'
 n=344;gap=10;edge=42;mid=34
 w=2*edge+4*n+2*gap+mid;h=2*n+365
 img=Image.new('RGB',(w,h),plain)
 d=ImageDraw.Draw(img)
 def txt(x,y,text,font=19,bold=False,fill=green,anchor='lt'):
  f=ImageFont.truetype('C:/Windows/Fonts/'+('segoeuib' if bold else 'segoeui')+'.ttf',font)
  d.text((x,y),text,fill=fill,font=f,anchor=anchor)
 d.rectangle((0,0,w,115),fill=green)
 txt(edge,21,'BALTIC     /     12 KM      •      RIBERAS',16,True,'#a4d5c3')
 txt(edge,49,'Geometría de los cauces',43,True,plain)
 txt(w-edge,33,'116 perfiles   ·   73 zonas',25,True,plain,'rt')
 txt(w-edge,73,'14 cortes reparados    /    5 protegidos',19,False,'#c7e7d8','rt')
 focus=read('detalle')
 for j,(k,title,ref) in enumerate([('B','Chiórnaya','Orilla norte'),('A','Pliussa','Recodo'),('D','Orédezh','Dos enlaces'),('E','Tigoda','Paso al tramo estrecho')]):
  left=edge+j%2*(2*n+gap+mid);y=145+j//2*(n+84)
  txt(left,y,title,26,True);txt(left+2*n+gap,y+5,ref,20,False,muted,'rt')
  x,z,r=focus[k]
  for i in [0,1]:
   a=left+i*(n+gap);b=y+43
   view=Image.open(U/'mapas'/f'{k}-{i}.webp')
   img.paste(view.resize((n,n),Image.Resampling.LANCZOS),(a,b))
   d.rounded_rectangle((a+11,b+11,a+93,b+41),5,fill=green if i else plain)
   txt(a+52,b+25,['Antes','Ahora'][i],17,True,plain if i else green,'mm')
   L=20 if r>50 else 10
   px=round(n*L/2/r)
   d.line([(a+14,b+n-22),(a+14,b+n-16),(a+14+px,b+n-16),(a+14+px,b+n-22)],fill=green,width=3)
   txt(a+14,b+n-41,f'{L} m',14,True)
 d.line([(edge,h-61),(w-edge,h-61)],fill='#cecec1',width=2)
 txt(edge,h-41,'Vista en planta del terreno y del agua compilada. El norte está arriba.',18,False,muted)
 txt(w-edge,h-41,'Referencia 9dcc4fc2   /   Sin abrir DayZ',18,True,muted,'rt')
 img.save(U/'Baltic-Riberas.png')
if __name__=='__main__':visor();sheet()
