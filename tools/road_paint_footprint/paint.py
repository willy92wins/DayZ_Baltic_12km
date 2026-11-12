"""Author recipe using KDTree; checker uses bucket distances and scalar neighborhoods."""
import math
from pathlib import Path
from functools import lru_cache
import numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import binary_dilation
from PIL import Image
from core import need,module,TILES

def sample_height(h,x,z):
    c=math.floor(x/6);r=math.floor((12282-z)/6);u=x/6-c;v=(12282-z)/6-r
    if u>=v:return (1-u)*float(h[r,c])+(u-v)*float(h[r,c+1])+v*float(h[r+1,c+1])
    return (1-v)*float(h[r,c])+(v-u)*float(h[r+1,c])+u*float(h[r+1,c+1])

def samples(xy,chains):
    result=[]
    for ids in chains:
        p=xy[ids];need(len(p)>=2,'CHAIN_LENGTH');st=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
        need(np.all(np.diff(st)>0),'ZERO_SEGMENT');s=np.arange(0,st[-1],.5)
        result.append(np.column_stack([np.interp(s,st,p[:,0]),np.interp(s,st,p[:,1])]))
    return np.vstack(result)

class Recipe:
    def __init__(self,d,independent=False):
        self.d=d;self.independent=independent
        pts=samples(d['xy'],d['chains'])
        # Sampling is the author's definition, shared input semantics. Distance
        # lookup and all patch-neighborhood operations are independent below.
        if independent:
            self.buckets={}
            for p in pts:self.buckets.setdefault((math.floor(p[0]/4),math.floor(p[1]/4)),[]).append(p)
            self.buckets={k:np.asarray(v) for k,v in self.buckets.items()}
        else:
            self.tree=cKDTree(pts)
            low=d['h0'].astype(float)-d['h1'].astype(float)>.5
            self.lowered=low[:-1,:-1]|low[1:,:-1]|low[:-1,1:]|low[1:,1:]
            mark=d['marks'];inc=mark[:-1,:-1]|mark[1:,:-1]|mark[:-1,1:]|mark[1:,1:]
            self.included=binary_dilation(inc,structure=np.ones((3,3),bool),iterations=1)|d['explicit']
    @lru_cache(None)
    def near(self,x,z):
        if not self.independent:return bool(self.tree.query([x,z],distance_upper_bound=6)[0]<=3.5)
        bx,bz=math.floor(x/4),math.floor(z/4)
        for ix in range(bx-1,bx+2):
            for iz in range(bz-1,bz+2):
                a=self.buckets.get((ix,iz))
                if a is not None and np.any(np.sum((a-[x,z])**2,axis=1)<=12.25):return True
        return False
    def low(self,r,c):
        if not self.independent:return bool(self.lowered[r,c])
        return any(float(self.d['h0'][r+i,c+j])-float(self.d['h1'][r+i,c+j])>.5 for i in (0,1) for j in (0,1))
    def wet(self,x,z,arm):
        h=sample_height(self.d['h'+str(arm)],x,z);p=float(self.d['p'+str(arm)][math.floor((12282-z)/6),math.floor(x/6)])
        return h<.75 or (math.isfinite(p) and h<p)
    def labels(self,x,z):
        near=self.near(x,z);r,c=math.floor((12282-z)/6),math.floor(x/6)
        return near and not self.wet(x,z,0),near and not self.low(r,c) and not self.wet(x,z,1)
    @lru_cache(None)
    def affected(self,r,c):
        if self.independent:
            included=bool(self.d['explicit'][r,c]) or any(bool(self.d['marks'][rr+i,cc+j]) for rr in range(max(0,r-1),min(2047,r+2)) for cc in range(max(0,c-1),min(2047,c+2)) for i in (0,1) for j in (0,1))
        else:included=bool(self.included[r,c])
        if included:return True
        return self.low(r,c) and any(self.labels(6*c+j+.5,12282-6*r-i-.5)[0] for i in range(6) for j in range(6))
    def zones(self,x,z):
        cells={(math.floor((12282-(z+dz+.5))/6),math.floor((x+dx+.5)/6)) for dz in range(-2,3) for dx in range(-2,3)}
        zone=any(self.affected(r,c) for r,c in cells)
        clear=self.d['clear'];row=12287-z
        small=bool(clear[row,x]);large=any(bool(clear[row+i,x+j]) for i in range(-3,4) for j in range(-3,4))
        return zone or large,zone or small

def ambiguous(base_label,new_label,zone_s,zone_m,equal_s,equal_m,overlap_disagrees=False):
    s=new_label if zone_s else base_label;m=new_label if zone_m else base_label
    unsure=(base_label!=new_label and (equal_s or equal_m)) or s!=m or overlap_disagrees
    return 2 if unsure else int(s and m)

class Images:
    def __init__(self,inputs,decode=True):
        self.items={};self.stats=[]
        dec=module('paint_paa_decoder',inputs.decoder) if decode else None
        for row in inputs.binding['layers']:
            tile=tuple(row['tile']);r=row['record'];pfx=r['entry'].split('/')[-1][0]
            need(all(str(Path(p)) in inputs.pins for p in (r['source_png'],row['regen_png'],r['png'],r['paa'])),'IMAGE_PIN_DOMAIN')
            base=np.asarray(Image.open(r['source_png']).convert('RGBA')).copy();new=np.asarray(Image.open(row['regen_png']).convert('RGBA')).copy();final=np.asarray(Image.open(r['png']).convert('RGBA')).copy()
            need(base.shape==new.shape==final.shape==(512,512,4),'IMAGE_SIZE')
            self.items[tile,pfx]=(base,new,final)
            if decode:
                im,mips=dec.read_paa(open(r['paa'],'rb').read(),0xff01 if pfx=='s' else 0xff05);a=np.asarray(im)
                need(a.shape==(512,512,4),'PAA_DIMENSION')
                delta=np.abs(a.astype(int)-final.astype(int));self.stats.append({'tile':list(tile),'prefix':pfx,'mips':mips,'max_abs_rgba':delta.max((0,1)).tolist(),'mean_abs_rgba':delta.mean((0,1)).tolist(),'equal_pixels':int(np.all(a==final,axis=2).sum()),'total_pixels':512**2})
        need(set(self.items)=={(t,p) for t in TILES for p in ('s','m')},'IMAGE_DOMAIN')
    def pixel(self,x,z,zones):
        equal={'s':False,'m':False};seen={'s':[],'m':[]};tiles=[]
        for a,b in TILES:
            col=x-(384*a-64);row=12288-384*b+64-1-z
            if not (0<=col<512 and 0<=row<512):continue
            tiles.append([a,b])
            for pfx,zone in zip(('s','m'),zones):
                base,new,final=self.items[(a,b),pfx];v0,v1,got=base[row,col],new[row,col],final[row,col]
                need(np.array_equal(got,v1 if zone else v0),'PATCH_PIXEL:'+str((a,b,pfx,x,z)))
                equal[pfx]|=bool(np.array_equal(v0,v1));seen[pfx].append(got)
        need(tiles,'TEXTURE_COVERAGE')
        disagree=any(any(not np.array_equal(a,arr[0]) for a in arr[1:]) for arr in seen.values())
        return equal['s'],equal['m'],disagree,tiles
    def rgb(self,x,z):
        for a,b in TILES:
            c=x-(384*a-64);r=12288-384*b+63-z
            if 0<=c<512 and 0<=r<512:return self.items[(a,b),'s'][2][r,c,:3]
        raise ValueError('TEXTURE_COVERAGE')
    def masks(self,x,z):
        rows=[]
        for (a,b),pfx in self.items:
            if pfx!='m':continue
            c=x-(384*a-64);r=12288-384*b+63-z
            if 0<=c<512 and 0<=r<512:rows.append([tuple(int(v) for v in a[r,c]) for a in self.items[(a,b),'m']])
        need(rows,'MASK_COVERAGE');return rows

def covering_tiles(x,z):
    return [(a,b) for a in range(32) for b in range(32) if 384*a-64<=x<384*a+448 and 12288-384*b-448<=z<12288-384*b+64]

def mask_uncertain(base,new,zs,zm,mask_rows,shared):
    # Author's slot0 is exact black with alpha255. It is also used by other
    # terrain classes; color is a necessary condition, never sufficient proof.
    black=(0,0,0,255);conflicts=0
    for b,n,final in mask_rows:
        conflicts+=int((base and b!=black) or (new and n!=black))
    uncertain=bool(conflicts) or any(final in shared or final==black for b,n,final in mask_rows)
    return uncertain,conflicts

def adjudicate(images,paints):
    """Exact RGBA contingency across all pinned mask samples and both epochs."""
    table={};allrows=[]
    for paint in paints:
        for p in paint['pixels']:
            x,z,base,new,*_=p;rows=images.masks(x,z);allrows.append((paint['id'],p,rows))
            for b,n,final in rows:
                for rgba,label in ((b,base),(n,new)):
                    key=','.join(map(str,rgba));counts=table.setdefault(key,[0,0]);counts[label]+=1
    shared={tuple(map(int,k.split(','))) for k,v in table.items() if all(v)};overlay={r['id']:{} for r in paints};stats=[]
    for paint in paints:
        n={'id':paint['id'],'unequal_sat_pixels':sum(not r[6] for r in paint['pixels']),'unequal_mask_pixels':sum(not r[7] for r in paint['pixels']),'zone_sat_pixels':sum(r[4] for r in paint['pixels']),'zone_mask_pixels':sum(r[5] for r in paint['pixels']),'unpinned_overlap_pixels':0,'mask_label_conflicts':0,'ambiguous_image_pixels':0}
        for identity,p,maskrows in allrows:
            if identity!=paint['id']:continue
            x,z,base,new,zs,zm=p[:6];outside=bool(set(covering_tiles(x,z))-set(TILES));uncertain,conflicts=mask_uncertain(base,new,zs,zm,maskrows,shared)
            cl=2 if outside or uncertain else p[-1];overlay[identity][x,z]=cl
            n['unpinned_overlap_pixels']+=int(outside);n['mask_label_conflicts']+=conflicts;n['ambiguous_image_pixels']+=int(uncertain)
        n['patch_discriminating']=n['unequal_sat_pixels']>0 or n['unequal_mask_pixels']>0;n['final_class_counts']={str(k):sum(v==k for v in overlay[paint['id']].values()) for k in (0,1,2)};stats.append(n)
    return overlay,{'method':'Exact mask RGBA versus base/regen labels; shared colors and black slot0 remain ambiguous. Black is necessary, not sufficient, for road paint and is not negative evidence when a shifted recipe labels it0.','contingency_columns':['label0','label1'],'rgba_contingency':table,'shared_rgba':[list(v) for v in sorted(shared)],'windows':stats}

def window(cap):
    q=cap['before'];return [math.floor(q[:,:,0].min())-5,math.ceil(q[:,:,0].max())+5,math.floor(q[:,:,2].min())-5,math.ceil(q[:,:,2].max())+5]

def measure_paint(recipe,images,cap):
    x0,x1,z0,z1=window(cap);rows=[]
    for z in range(z0,z1):
        for x in range(x0,x1):
            base,new=recipe.labels(x+.5,z+.5);zones=recipe.zones(x,z);eqs,eqm,seam,tiles=images.pixel(x,z,zones)
            rows.append([x,z,int(base),int(new),int(zones[0]),int(zones[1]),int(eqs),int(eqm),int(seam),ambiguous(base,new,*zones,eqs,eqm,seam)])
    return {'id':cap['id'],'window':[x0,x1,z0,z1],'columns':['x','z','base','regen','zone_s','zone_m','same_s','same_m','overlap_disagreement','class'],'class_legend':{'0':'outside_recipe_paint','1':'recipe_paint','2':'ambiguous'},'pixels':rows}
