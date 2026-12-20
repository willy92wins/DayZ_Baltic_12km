from puertos import *
def panel(k,db,grid=baseg,win=None,n=530,layers=True,labels=14):
 x,z,r=win or ventanas[k]
 m,w,b=scene(db,grid,x,z,r,n)
 img=draw(m,w,b,2*r/(n-1));im=ImageDraw.Draw(img,'RGBA')
 def pix(a,b):return round((n-1)*.5+(a-x)*(n-1)/(2*r)),round((n-1)*.5-(b-z)*(n-1)/(2*r))
 if layers:
  for key,color in [('firme','#5a4434'),('rail','#491f25')]:
   for tri in surveydb.local(key,x,z,r):
    im.polygon([pix(a,c) for a,y,c in tri],fill=color)
  for X in range(6*int((x-r)//6),x+r+2,6):
   for Z in range(6*int((z-r)//6),z+r+2,6):
    i=where(X,Z);a,c=pix(X,Z)
    color='#262f31'
    for name,rgb in [('apoyos','#853c93'),('ambiental','#af481f'),('humedal','#0b672b'),('navegable','#182ea5'),('firme','#573639'),('tren','#2c2230')]:
     if fixed[name][i]:
      im.rectangle([pix(X-3,Z+3),pix(X+3,Z-3)],fill=rgb+'68')
      color=rgb
    if labels:im.text((a,c),('%d'%round(grid[i]*100)),anchor='mm',font=imgfont(labels,True),fill=color,stroke_width=1,stroke_fill='#ffffff9f')
  for X,Y,Z in near(roots,x,z,r):a,c=pix(X,Z);im.ellipse([a-2,c-2,a+2,c+2],fill='#cc2222')
  if k in casos:
   for q in ['ini','fin']:
    a,c=pix(*casos[k][q]);im.ellipse([a-6,c-6,a+6,c+6],fill='#ffee41',outline='#333333')
 return img
surveydb=Inventory(kinds=['firme','rail'])
if __name__=='__main__':
 db,v=layers0()
 for i,grp in enumerate([['Z1','SU','SA','LE'],['VR','P']]):
  n=565
  sheet=Image.new('RGB',(n*2,(n+22)*(len(grp)//2)),'#143734')
  for j,k in enumerate(grp):
   x,z,r=ventanas[k];a,b=j%2*n,j//2*(n+22)
   sheet.paste(panel(k,db,n=n,labels=12),(a,b+22))
   ImageDraw.Draw(sheet).text((a+5,b),f'{k}    X{x} Z{z}    radio {r}',font=imgfont(15,True),fill='white')
  sheet.save(P/f'lim{i}.png')
