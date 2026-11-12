"""Offline display of measured domain; not a renderer or a new acceptance run."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from core import *
from paint import Images,adjudicate
from geometry import face_parts,plane,geos_positive
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Polygon as DrawPolygon,Patch
from shapely.geometry import Polygon
from shapely.ops import unary_union

def main(out,receipt_path,dest):
    need(not dest.exists(),'FIGURE_EXISTS');dest.mkdir()
    inputs=Inputs();d=inputs.data();doc=read(out/'product.json');receipt=read(receipt_path)
    need(receipt['product_sha256']==sha(out/'product.json'),'FIGURE_INPUT');images=Images(inputs,False)
    overlay,proof=adjudicate(images,doc['paint']);need(proof==receipt['mask_image_proof'],'FIGURE_ADJUDICATION')
    fig,axes=plt.subplots(2,2,figsize=(13,11));colors=ListedColormap([(0,0,0,0),(.2,.65,1,.42),(1,.75,0,.55)])
    for ax,cap,painter,result in zip(axes.ravel(),d['caps'],doc['paint'],receipt['caps']):
        x0,x1,z0,z1=painter['window'];rgb=np.array([[images.rgb(x,z) for x in range(x0,x1)] for z in range(z0,z1)]);cl=np.array([overlay[cap['id']][p[0],p[1]] for p in painter['pixels']]).reshape(z1-z0,x1-x0)
        ax.imshow(rgb,origin='lower',extent=(x0,x1,z0,z1));ax.imshow(cl,origin='lower',extent=(x0,x1,z0,z1),vmin=0,vmax=2,cmap=colors,interpolation='nearest')
        positive=[]
        for q in cap['after']:
            b=plane(q)
            for key,p,h,w in face_parts(q,d['h'],d['field']):
                if max(b(v)-h(v) for v in p.exterior.coords)>0:
                    hit=geos_positive(p,lambda v:b(v)-h(v))
                    if hit.area:positive.append(hit)
        for shape,color,alpha in ((unary_union([Polygon(q[:,[0,2]]) for q in cap['after']]),'white',0), (unary_union(positive),'#ff5e4d',.8)):
            for p in (list(shape.geoms) if shape.geom_type=='MultiPolygon' else [shape]):
                if p.is_empty:continue
                ax.add_patch(DrawPolygon(list(p.exterior.coords),closed=True,facecolor=color if alpha else 'none',edgecolor=color,alpha=alpha if alpha else 1,linewidth=1))
        above=sum(v['after'][2] for v in result['by_paint_class'].values());unsure=result['by_paint_class'].get('2',{}).get('area_m2',0)
        ax.set_title(f"{cap['site']} · {cap['category']} · {cap['id']}\nÁrea XZ {result['face_area_m2']:.2f} m²; ambigua {unsure:.2f} m²; B>H {above:.2f} m²",fontsize=10)
        ax.set(xlim=(x0,x1),ylim=(z0,z1),xlabel='X (m)',ylabel='Z norte (m)');ax.ticklabel_format(useOffset=False,style='plain');ax.set_aspect('equal')
    fig.suptitle('Cuatro remates completos · pintura histórica y terreno SOURCE actual',fontsize=15)
    fig.legend(handles=[Patch(color='#33a6ff',label='Pintura sin ambigüedad de máscara'),Patch(color='#ffc000',label='Grava / posible pintura, no distinguible'),Patch(color='#ff5e4d',label='Lecho sobre terreno B>H'),Patch(facecolor='#555555',edgecolor='white',label='Contorno completo del remate (blanco)')],loc='lower center',ncol=2)
    fig.tight_layout(rect=(0,.07,1,.95));fig.savefig(dest/'caps.png',dpi=150);plt.close(fig);inputs.verify()
    dump(dest/'figure.json',{'product_sha256':sha(out/'product.json'),'consumer_sha256':sha(receipt_path),'image_sha256':sha(dest/'caps.png'),'limits':receipt['limits'],'display_only':True})
if __name__=='__main__':main(Path(sys.argv[1]),Path(sys.argv[2]),Path(sys.argv[3]))
