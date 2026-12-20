from sSuelto import *
centro['ZB']=(1431.5,1154.7,17.);zonas.update(centro)
focus['ZB']=[(1431.38,1154.3,4.07,5.02)]
def campoZ(d,n):
 X,Z,W,G,J,U,T,wet,real,step,lv,sd,F=estado(d)
 t=parts0()['ZP_0']
 layer=mas(d,t)
 hoy=np.maximum(F,layer)
 # La rápida y el fondo de la desembocadura se mantienen. Se construye una
 # playa en la punta y se prolonga la transición de suelo sólo por la banda seca.
 w=edt(~((W>np.maximum(G,hoy)+.008)|(U>np.maximum(J,hoy)+.008)))*step
 q=focos(n,X,Z)*fade((w-.004)/.32)*(1.-fade((w-1.42)/.92))
 smooth=blur(np.maximum(G,hoy),.354/step)
 h=np.minimum(np.maximum(smooth+.024,G+.027),G+.099)
 g=F-.062+(h-F+.062)*q
 return np.maximum(g,layer)
if __name__=='__main__':
 cambios()
 construir('ZB',S/'franja5',campoZ,step=.094)
