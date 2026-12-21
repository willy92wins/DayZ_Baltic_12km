"""Approximate out-of-focus distant canopy with a spherical Gaussian filter on Blender's CC0 sky."""
import bpy,numpy as np
def filtered_sky(panorama):
    src=bpy.data.images.load(str(panorama))
    w,h=src.size[:];pixels=np.empty(w*h*4,dtype=np.float32);src.pixels.foreach_get(pixels)
    lum=pixels.reshape(h,w,4);sigma=max(1.7,w*.0075);radius=int(3*sigma)+1
    offsets=np.arange(-radius,radius+1);weights=np.exp(-.5*(offsets/sigma)**2);weights/=weights.sum()
    for axis in (0,1):
        field=lum.copy()
        for i,k in enumerate(offsets):
            if axis: sample=np.roll(field,k,axis)
            else: sample=field[np.clip(np.arange(h)-k,0,h-1)]
            if i==0:lum=sample*weights[i]
            else:lum+=sample*weights[i]
    img=bpy.data.images.new('Dosel lejano · estudio',width=w,height=h,alpha=False,float_buffer=True)
    img.pixels.foreach_set(np.asarray(lum,dtype=np.float32).ravel());img.pack()
    bpy.data.images.remove(src)
    return img
