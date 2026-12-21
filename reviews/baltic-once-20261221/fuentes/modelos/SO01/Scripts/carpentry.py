"""Visual joinery. UV crops stay inside the useful grain of installed vanilla boards."""
import math
import random

def clad(parts, part, face_index, material, run_axis, width_axis, pitch, seed):
    face=part['f'][face_index]
    source=[part['v'][j] for j in face]
    fixed_axis=3-run_axis-width_axis
    edge=source[0][fixed_axis]
    long0,long1=[f(p[run_axis] for p in source) for f in (min,max)]
    short0,short1=[f(p[width_axis] for p in source) for f in (min,max)]
    vertices=[];faces=[];coords=[]
    for row in range(math.floor(short0/pitch), math.ceil(short1/pitch)):
        bot,top=max(short0,row*pitch),min(short1,(row+1)*pitch)
        if top-bot<.00001:continue
        row_rng=random.Random(seed+row*173)
        left=-10-row_rng.uniform(0,2.1)
        while left<long1:
            length=row_rng.uniform(2.8,4.35)
            a,b=max(long0,left),min(long1,left+length)
            # One source plank band per piece. The diffuse and normal share UVs.
            u0=row_rng.uniform(.10,.82);v0=row_rng.uniform(.12,.25)
            flip=row_rng.random()>.5
            if b-a>.00001:
                base=len(vertices)
                for src in source:
                    t=a if abs(src[run_axis]-long0)<.00001 else b
                    h=bot if abs(src[width_axis]-short0)<.00001 else top
                    p=list(src);p[run_axis]=t;p[width_axis]=h;p[fixed_axis]=edge
                    vertices.append(p)
                    u=u0+.054*(h-row*pitch)/pitch
                    v=v0+.64*((t-left)/length if not flip else 1-(t-left)/length)
                    coords.append((u,v))
                faces.append(tuple(base+j for j in range(4)))
            left+=length
    part.setdefault('visual_faces',list(part['f'])).remove(face)
    parts.append(dict(n='Tarima de paso' if width_axis==1 else 'Entablado interior',m=material,v=vertices,f=faces,l=3,c=False,r=False,coords=coords))

def finish(parts):
    for p in parts[:]:
        if p['n']=='Tarima y cimentación':
            clad(parts,p,1,'floor',0,1,.22,237)
        if p['n'] in ('Testero','Bastidor de madera'):
            axis=0 if p['n']=='Testero' else 1
            mid=sum(v[axis] for v in p['v'])/len(p['v'])
            face=(3 if mid<0 else 5) if axis==0 else (4 if mid<0 else 2)
            # Same crop schedule continues on both sides of each opening.
            clad(parts,p,face,'clad',1-axis,2,.185,873+axis*513+(0 if mid<0 else 317))
        if p['n']=='Testa hendida':
            # Only the outward disc of this thin inlay is visible inside a log.
            p['visual_faces']=p['f'][:5]

