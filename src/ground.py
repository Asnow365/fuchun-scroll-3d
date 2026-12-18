"""Continuous, conforming terrain. One horizontal and vertical unit is 30 metres."""
import numpy as np
from scipy import ndimage as nd
from pathlib import Path
from PIL import Image
from scipy.spatial import cKDTree
DT=np.dtype([('p','<f4',(3,3)),('color','u1',3),('id','u1'),('uv','<i2',6),('g','<f4')])
raw=np.asarray(Image.open('data/d.tif'),np.float32)
water=np.load('demo/cache/river.npz')
route,wet=water['route'],water['wet']
# Local bank relief. Interpolate the two reaches to a common reflective surface.
base=np.interp(np.arange(2401)-1200,[-900,-200,175,423,435,1200],[2,3,5,7,23,23])
H=np.where(wet,0.,np.maximum(.094,(raw-base[:,None])/30)).astype('<f4')
sites=[(-977,1035),(-845,929),(-815,786),(-837,774),(-757,726),(-609,570),(-546,462),(-590,325),(-607,272),(-498,22),(-530,26),(-417,-3),(-291,-134),(-232,-209),(-157,-213),(-90,-233),(-42,-275),(38,-408),(117,-474),(133,-421),(471,-817),(226,-552),(352,-742),(423,-813),(508,-843),(694,-829),(903,-964),(967,-1047)]
tree=cKDTree(route)
def detail(x,z):
 return min([np.hypot(x-i,z-j) for i,j in sites])<40 or tree.query([x,z])[0]<27
def grid():
 # Eight-post tiles, progressively denser at shore, settlements and on the massif.
 # Neighbours share every boundary vertex, even across level changes.
 tz,tx=np.mgrid[-1200:1200:8,-1400:1400:8]+4
 def fold(a,fn):
    return fn(a[:-1,:-1].reshape(300,8,350,8),axis=(1,3))
 high=fold(H,np.max)
 shore=nd.maximum_filter(fold(wet,np.max),3)&(~nd.minimum_filter(fold(wet,np.min),3))
 distance=tree.query(np.stack((tx,tz),-1))[0]
 near=distance<37
 for x,z in sites:near|=(np.hypot(tx-x,tz-z)<49)
 mid=distance<205
 stride=np.where(near,1,np.where((mid&(shore|(high>4)))|((high>21)),2,np.where(shore|mid|(high>2),4,8)))
 ts=[]
 def ind(i,j):return (i+1200)*2801+j+1400
 for step in (1,2,4,8):
    mask=stride==step
    sides=[np.minimum(stride,np.roll(stride,n,axis=m)) for n,m in [(1,1),(-1,0),(-1,1),(1,0)]]
    diff=np.any([b<stride for b in sides],0)
    row=tz[mask&~diff]-4;col=tx[mask&~diff]-4
    a=ind(row,col)[:,None]+np.array([i*2801+j for i in range(0,8,step) for j in range(0,8,step)])
    a=a.ravel()
    ts.append(np.stack((a,a+2801*step,a+2802*step,a,a+2802*step,a+step),1).reshape(-1,3))
    border=[]
    for i,j in np.argwhere(mask&diff):
        pitch=[int(s[i,j]) for s in sides]
        orig=int(ind(tz[i,j]-4,tx[i,j]-4))
        for u in range(0,8,step):
            for v in range(0,8,step):
                a=orig+u*2801+v
                r=[pitch[0] if v==0 else step,pitch[1] if u+step==8 else step,pitch[2] if v+step==8 else step,pitch[3] if u==0 else step]
                poly=[a+q*2801 for q in range(0,step,r[0])]
                poly +=[a+step*2801+q for q in range(0,step,r[1])]
                poly +=[a+step*2802-q*2801 for q in range(0,step,r[2])]
                poly +=[a+step-q for q in range(0,step,r[3])]
                if len(poly)==4:border.extend([(poly[0],poly[1],poly[2]),(poly[0],poly[2],poly[3])])
                else:border.extend([(a+1401*step,b,poly[(n+1)%len(poly)]) for n,b in enumerate(poly)])
    if border:ts.append(np.asarray(border))
    print('terrain stride',step,mask.sum(),flush=True)
 return np.concatenate(ts).astype('i4')
def dye():
 # Tinted paper, warm flat washes and directional dry-brush marks.
 rng=np.random.default_rng(1350)
 def sample(s):return nd.gaussian_filter(rng.standard_normal(H.shape,dtype='f'),s)*s*3.5
 h=nd.gaussian_filter(H,1.68)
 dz,dx=np.gradient(h)
 shade=np.clip(dx*.67-dz*.44,-.49,.33)
 k=sample(4.1)
 erode=(h-nd.gaussian_filter(h,6.2))
 roughness=np.sqrt(dx**2+dz**2)
 slope=np.clip(roughness*2.4,0,1)
 p=np.clip((h-.16)*.53,0,1)
 tone=191-15*sample(1.43)-11*k+41*shade-17*slope+12*erode-19*p
 # Dots gather in branching ridge bands. Uninked dry slopes catch the light.
 moss=np.clip(1.61*(sample(.72)+.66*k-1.18),0,1)*np.clip(.21+p,0,1)
 tone=np.clip(tone-67*moss,54,228)
 rgb=tone[:,:,None]*np.float32([1.025,.996,.921])
 rgb+=p[:,:,None]*np.float32([-3,0,6])
 rgb[wet]=[151,157,149]
 rgb[wet&nd.maximum_filter(~wet,3)]=[129,124,109]
 return np.clip(rgb,0,255).astype('u1')
def build():
 p=Path('demo/cache');p.mkdir(exist_ok=True,parents=True)
 f=grid()
 rgb=dye()
 v=np.unique(f)
 print(len(v),'vertices',len(f),'faces')
 # The only free boundary is the 84 x 72 km perimeter.
 edge=np.concatenate([f[:,[i,(i+1)%3]] for i in range(3)])
 key=np.min(edge,axis=1).astype('i8')*H.size+np.max(edge,axis=1)
 e,c=np.unique(key,return_counts=True)
 assert c.max()==2
 edge=e[c==1]
 x,z=edge//H.size,edge%H.size
 assert np.all(((x%2801==z%2801)&np.isin(x%2801,[0,2800]))|((x//2801==z//2801)&np.isin(x//2801,[0,2400])))
 assert len(v)-len(e)+len(f)==1
 print('boundary edges',len(edge),'Euler 1, conforming')
 np.savez(p/'terrain.npz',f=f,rgb=rgb)
 with (p/'t.bin').open('wb') as stream:
    for m in range(0,len(f),150000):
        ind=f[m:m+150000]
        batch=np.zeros(len(ind),DT)
        z,x=np.divmod(ind,2801)
        batch['p']=np.stack((x-1400,H[z,x],z-1200),axis=-1)
        g=rgb[z,x]
        batch['uv'].view('u1').reshape(-1,12)[:,:9]=g.reshape(-1,9)
        batch['color']=g.mean(1)
        water=wet[z,x].all(1)
        batch['id']=np.where(water,2,5)
        batch.tofile(stream)
def height(x,z):
 x+=1400;z+=1200
 i=int(z);j=int(x);a=x-j;b=z-i
 return float(H[i,j])*(1-max(a,b))+float(H[i+1,j+1])*min(a,b)+float(H[i,j+1])*max(0,a-b)+float(H[i+1,j])*max(0,b-a)
if __name__=='__main__':build()
