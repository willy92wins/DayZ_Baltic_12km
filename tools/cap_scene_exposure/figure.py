from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from inputs import *
from coverage import positive_parts
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as DrawPolygon,Patch
from shapely.geometry import Polygon
from shapely.ops import unary_union

def main(out,receipt_path,dest):
    need(not dest.exists(),'FIGURE_EXISTS');dest.mkdir();s=Inputs();proof=read(receipt_path);need(proof['coverage_sha256']==sha(out/'coverage.json'),'COVERAGE_PIN')
    fig,axes=plt.subplots(2,2,figsize=(12,10))
    for ax,cap,r in zip(axes.ravel(),s.caps,proof['caps']):
        polygons=[p for key,p,b in positive_parts(cap,s.h)]
        for shapes,color in (([Polygon(q[:,[0,2]]) for q in cap['vertices']],'#dddddd'),(polygons,'#ff7362'),([Polygon(p) for f in r['free_in_all_frames_fragments'] for p in f['polygons']],'#39aa74')):
            merged=unary_union(shapes)
            for p in list(merged.geoms) if merged.geom_type=='MultiPolygon' else [merged]:
                if p.is_empty:continue
                ax.add_patch(DrawPolygon(list(p.exterior.coords),facecolor=color,edgecolor='none'))
                for hole in p.interiors:ax.add_patch(DrawPolygon(list(hole.coords),facecolor='white',edgecolor='none'))
        lo,hi=cap['region'];ax.set(xlim=(lo[0]-3,hi[0]+3),ylim=(lo[2]-3,hi[2]+3),xlabel='X (m)',ylabel='Z norte (m)');ax.set_aspect('equal');ax.ticklabel_format(useOffset=False,style='plain')
        ax.set_title(f"{cap['id']} · {cap['category']}\nLibre dentro del censo, 4 hipótesis: {r['free_in_all_frames_area_m2']:.4f} m²",fontsize=10)
    fig.suptitle('Remates: cobertura vertical SOURCE de otras superficiesVisual')
    fig.legend(handles=[Patch(color='#dddddd',label='Cap completo'),Patch(color='#ff7362',label='B>H, posiblemente cubierto'),Patch(color='#39aa74',label='B>H, sin otra Visual encima en4hipótesis')],loc='lower center',ncol=2)
    fig.tight_layout(rect=(0,.08,1,.95));fig.savefig(dest/'coverage.png',dpi=150);plt.close(fig);s.verify();dump(dest/'figure.json',{'coverage_sha256':sha(out/'coverage.json'),'consumer_sha256':sha(receipt_path),'image_sha256':sha(dest/'coverage.png'),'limits':LIMITS})
if __name__=='__main__':main(Path(sys.argv[1]),Path(sys.argv[2]),Path(sys.argv[3]))
