from pathlib import Path
import sys,math
sys.path.insert(0,str(Path(__file__).resolve().parent))
from source import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection

def main(out,receipt_path,dest):
    proof=read(receipt_path);need(proof['status'] in ('SOURCE_CAP_LATERAL_SEGMENTS_CONSUMED','SOURCE_CAP_LATERAL_REVIEW_GUARDS_VERIFIED') and proof['product_sha256']==sha(out/'rays.json'),'CONSUMED_PRODUCT');doc=read(out/'rays.json');s=Source();dest.mkdir(exist_ok=False)
    fig,axes=plt.subplots(2,2,figsize=(12,10))
    for ax,cap,result in zip(axes.ravel(),s.caps,proof['caps']):
        ax.add_collection(PolyCollection([q[:,[0,2]] for q in cap['vertices']],facecolors='#dddddd',edgecolors='none'))
        probes=[p for p in s.probes if p['cap']==cap['id']]
        for p in probes:
            o=unpack_point(p['origin']);t=unpack_point(p['target']['point']);free=p['index'] in result['free_probes_all_frames'];color='#198754' if free else '#be4141'
            ax.plot([float(o[0]),float(t[0])],[float(o[2]),float(t[2])],color=color,lw=1.3);ax.plot(float(o[0]),float(o[2]),'o',color=color);ax.annotate(str(p['index']),(float(o[0]),float(o[2])),xytext=(3,4),textcoords='offset points')
        ax.plot(float(t[0]),float(t[2]),'*',color='black',markersize=10);ax.autoscale();ax.set_aspect('equal');ax.ticklabel_format(useOffset=False,style='plain');ax.set(xlabel='X (m)',ylabel='Z norte (m)',title=f"{cap['id']}: {len(result['free_probes_all_frames'])}/8 libres en 4 marcos")
    fig.suptitle('Segmentos SOURCE fijos: verde libre conservador, rojo bloqueado/inconcluso');fig.tight_layout(rect=(0,0,1,.95));fig.savefig(dest/'rays.png',dpi=150);plt.close(fig)
    fig,axes=plt.subplots(2,2,figsize=(12,9));selected=[]
    for ax,result in zip(axes.ravel(),proof['caps']):
        identity=result['id'];index=min(result['free_probes_all_frames'],default=0);p=next(p for p in s.probes if (p['cap'],p['index'])==(identity,index));o=unpack_point(p['origin']);t=unpack_point(p['target']['point']);d=sub(t,o);length=math.hypot(float(d[0]),float(d[2]));tri,keys=terrain_triangles(s.h,o,t)
        for q in tri:
            flat=q.copy();flat[:,1]=0;kind,interval=barycentric_segment((o[0],F(0),o[2]),(t[0],F(0),t[2]),flat)
            if interval is None:continue
            hp=saved.geom.plane(q,True);pts=[add(o,d,v) for v in interval];ys=[float(hp((v[0],v[2]))) for v in pts];ax.plot([float(v)*length for v in interval],ys,color='#777777',lw=1,alpha=.5)
        color='#198754' if result['free_probes_all_frames'] else '#be4141';ax.plot([0,length],[float(o[1]),float(t[1])],color=color,lw=2,label='Segmento');ax.plot(length,float(t[1]),'*',color='black');ax.set(xlabel='Distancia XZ desde ojo (m)',ylabel='Y SOURCE (m)',title=f'{identity}: perfil de sonda {index}, H en ambas diagonales');selected.append({'cap':identity,'probe':index})
    fig.suptitle('Perfiles: gris terreno posible; línea de consulta, no ruta jugable');fig.tight_layout(rect=(0,0,1,.95));fig.savefig(dest/'profiles.png',dpi=150);plt.close(fig);s.verify()
    dump(dest/'figure.json',{'product_sha256':sha(out/'rays.json'),'consumer_sha256':sha(receipt_path),'images':{n:sha(dest/n) for n in ('rays.png','profiles.png')},'profile_selection_for_display_only':selected,'limits':LIMITS})
if __name__=='__main__':main(Path(sys.argv[1]),Path(sys.argv[2]),Path(sys.argv[3]))
