"""Render a seamless moving orthographic projection of the entire river.
One matrix per vertex parameterized by world easting along the scroll.
Bands only limit framebuffer memory, all use the same axis and lighting.
"""
from views import *
from math import sin,cos,pi
from scipy.ndimage import gaussian_filter1d
def axis(a):
    x,z=np.load('demo/cache/river.npz')['route'].T
    u=np.rint(x*cos(a)-z*sin(a)).astype('i')+2048
    v=-x*sin(a)-z*cos(a)
    mid=np.zeros(4097)
    count=np.zeros(4097)
    np.add.at(mid,u,v);np.add.at(count,u,1)
    on=np.where(count>0)[0]
    q=np.interp(np.arange(4097),on,mid[on]/count[on])
    q=gaussian_filter1d(q,45,mode='nearest').astype('f')
    print('survey',min(u)-2048,max(u)-2048,q.min(),q.max(),max(abs(q[u]-v)),np.abs(np.diff(q)).max(),flush=True)
    q.tofile('demo/cache/river-axis.bin')
def scroll(preview=False):
    a=-pi*.75
    axis(a)
    size=2 if preview else 12
    w=3120*size
    h=137*size
    # Orthographic footprint 3,120 x 137 units, pitched toward the far bank.
    n=260*size if preview else 130*size
    pad=size*6
    d=2240.
    draw=open_city(n+pad*2,h)
    full=Image.new('RGB',(w,h))
    for i in range(0,w,n):
        u=-1590+(i+n/2)/size
        cam=[u*cos(a),12,-u*sin(a),d,a,.369,6,.067,-1.12,.17,d/137,1]
        im=Image.fromarray(draw(cam))
        full.paste(im.crop((pad,0,pad+n,h)),(i,0))
        print(i,flush=True)
    if preview:
        full.save('checks/draft.jpg',quality=94)
    else:
        full.save('Fuchun-Scroll.jpg',quality=94,subsampling=0)
        full.resize((6240,274),Image.Resampling.LANCZOS).save('media/Scroll.jpg',quality=94)
if __name__=='__main__':scroll('preview' in sys.argv)
