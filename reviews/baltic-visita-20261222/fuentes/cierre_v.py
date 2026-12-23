from lente_v import *
def encuadres(k):
 cameras={}
 for p in registro(k)['puertas']:
  if p['paso']in cameras:continue
  x=(p['lo']+p['hi'])/2
  z=p['base']
  mid=np.array([x,p['fijo'],z+p['altura']*.5])
  der=np.array([1,0,0]);out=np.array([0,1,0])*(np.sign(p['mitad'][1]-p['fijo']) or 1)
  if p['axis']=='y':
   mid=mid[[1,0,2]]
   der=der[[1,0,2]];out=np.array([np.sign(p['mitad'][0]-p['fijo'])or 1,0,0])
  dst=3.18 if p['altura']>2.31 else 2.71
  ang=82
  if p['paso']=='Caja':dst=1.589;ang=100
  if p['paso'] in ('Vapor','Lavado'):dst=1.713;ang=103
  eye=mid+der*.127+dst*out;eye[2]=z+1.654
  cameras[p['paso']]=[eye.tolist(),mid.tolist(),ang]
 return cameras
def hoja(ks,fname,w=347):
 from PIL import ImageDraw,ImageFont
 fotos=[];h=int(w*.72)
 for k in ks:
  cams=encuadres(k)
  if not cams:continue
  vis=Visor(k,False)
  for n,a in cams.items():
   im=vis.foto(*a,w=2*w,h=2*h).resize((w,h),Image.Resampling.LANCZOS)
   fotos.append((k+'  /  '+n,im))
  del vis;modelo.cache_clear()
  print(k,len(cams),flush=True)
 f=Image.new('RGB',(3*w,math.ceil(len(fotos)/3)*(h+21)),(27,30,31))
 d=ImageDraw.Draw(f);font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',14)
 for i,(n,im)in enumerate(fotos):
  x=(i%3)*w;y=(i//3)*(h+21);f.paste(im,(x,y+21))
  d.text((x+5,y),n,fill=(245,244,240),font=font)
 f.save(RES/fname,quality=95)
if __name__=='__main__':hoja(sys.argv[1:]or KS,'cierres.jpg',308)
