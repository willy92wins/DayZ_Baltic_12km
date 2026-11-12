from pathlib import Path
from fractions import Fraction as F
import json,math,sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection,PolyCollection
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import sha,dump,need

product=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(exist_ok=False)
value=json.loads((product/'boundary.json').read_bytes());proof=json.loads((product/'consumed-r1.json').read_bytes())
need(sha(product/'boundary.json')==proof['boundary_sha256'],'BOUNDARY_PIN')
edges=value['edges'];seams=set(proof['free_seam_in_all_frames'])
need(not proof['free_exterior_in_all_frames'] and len(seams)==7,'RENDER_SCOPE')
fraction=lambda r:float(F(*r))
fig=plt.figure(figsize=(14,11),layout='constrained');gs=fig.add_gridspec(2,2,height_ratios=[1.2,1])
axes=[fig.add_subplot(gs[0,0]),fig.add_subplot(gs[0,1])];profile=fig.add_subplot(gs[1,:])
for label,color in (('cs_kit_118_0000.npz','#c9cdd4'),('cs_kit_118_0012.npz','#e5d9bd')):
    r=next(r for name,r in value['inputs'].items() if name.endswith(label));p=Path(r['path']);need(sha(p)==r['sha256'],'MESH_PIN')
    with np.load(p,allow_pickle=False) as z:tri=z['bed'][:,:3][:,:,[0,2]]
    for ax in axes:ax.add_collection(PolyCollection(tri,facecolors=color,edgecolors='#ffffff55',linewidths=.25))
segments=[np.asarray([e['a'],e['b']])[:,[0,2]] for e in edges]
values=[max(fraction(x) for g in e['grid'] for x in g['b_minus_h']) for e in edges]
for ax in axes:
    lc=LineCollection(segments,cmap='coolwarm',norm=plt.Normalize(-1.5,1.5),linewidths=2);lc.set_array(np.array(values));ax.add_collection(lc)
    for e in edges:
        if e['id'] not in seams:continue
        p=e['probe'];target=np.array([fraction(v) for v in p['target']]);origin=np.array([fraction(v) for v in p['origin']])
        ax.annotate('',xy=target[[0,2]],xytext=origin[[0,2]],arrowprops={'color':'#065fd4','arrowstyle':'->','lw':1})
    ax.set_aspect('equal');ax.set_xlabel('X SOURCE (m)');ax.set_ylabel('Z SOURCE (m)');ax.ticklabel_format(useOffset=False);ax.grid(alpha=.15)
pts=np.concatenate(segments);axes[0].set_xlim(pts[:,0].min()-3,pts[:,0].max()+3);axes[0].set_ylim(pts[:,1].min()-3,pts[:,1].max()+3)
axes[0].set_title('116 aristas del piloto · gris: pieza 0000\nbeige: pieza vecina 0012')
axes[1].set_xlim(8256,8262);axes[1].set_ylim(8940,8945.5);axes[1].set_title('7 segmentos libres terminan en juntas\ncontinuidad exacta, interiores a lados opuestos')
fig.colorbar(lc,ax=axes,label='Máximo B−H de cada arista (m)',shrink=.7)

# Walk the closed boundary by endpoint identity; no array order masquerading as distance.
byvertex={}
for i,e in enumerate(edges):
    for name in ('a','b'):byvertex.setdefault(tuple(e[name]),[]).append(i)
need(all(len(v)==2 for v in byvertex.values()),'RENDER_LOOP')
start=min(byvertex);current=start;used=set();distance=0
while len(used)<len(edges):
    choices=[i for i in byvertex[current] if i not in used];need(bool(choices),'RENDER_DISCONNECTED')
    i=min(choices);used.add(i);e=edges[i];reverse=tuple(e['b'])==current
    length=math.dist(e['a'],e['b']);segments_e=list(reversed(e['grid'])) if reverse else e['grid']
    for part in segments_e:
        ts=list(map(fraction,part['t']));gap=list(map(fraction,part['b_minus_h']))
        if reverse:ts=[1-ts[1],1-ts[0]];gap=gap[::-1]
        profile.plot([distance+t*length for t in ts],gap,color='#174d91' if e['category']=='BODY' else '#b05c1a',lw=1.5)
    if e['probe'] is not None:
        t=fraction(e['probe']['t']);where=distance+(1-t if reverse else t)*length
        profile.scatter([where],[fraction(e['probe']['target_above_source_terrain'])],s=24 if e['id'] in seams else 10,
          color='#065fd4' if e['id'] in seams else '#222222',marker='D' if e['id'] in seams else '.',zorder=3)
    current=tuple(e['a'] if reverse else e['b']);distance+=length
need(current==start,'RENDER_NOT_CLOSED')
profile.axhline(0,color='black',lw=.8);profile.grid(alpha=.2);profile.set_xlabel('Distancia acumulada sobre el perímetro 3D (m)');profile.set_ylabel('B−H SOURCE (m)')
profile.set_title('Perfiles completos: marrón CAP_START · azul BODY\n39 puntos interiores seleccionados; 7 rombos azules corresponden a juntas, no a taludes exteriores')
fig.suptitle('kit118_0000: perímetro y segmentos geométricos SOURCE',fontsize=17)
fig.supxlabel('Cuatro hipótesis de pose; caras opacas y quads conservadores. No acredita render, agua física ni ausencia de exposición.',fontsize=10)
for suffix in ('png','svg'):fig.savefig(out/('boundary-context.'+suffix),dpi=150)
plt.close(fig)
dump(out/'receipt.json',{'status':'BOUNDARY_CONTEXT_RENDERED','boundary_sha256':sha(product/'boundary.json'),
  'consumed_sha256':sha(product/'consumed-r1.json'),'boundary_3d_length_m':distance,'edges':len(used),'images':[
  {'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(out.glob('boundary-context.*'))]})
print(json.dumps({'status':'BOUNDARY_CONTEXT_RENDERED','edges':len(used),'boundary_3d_length_m':distance}))
