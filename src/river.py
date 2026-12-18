"""Route along the deepest interior of the mapped permanent-water mask."""
import numpy as np
from scipy import ndimage as nd
from PIL import Image
from pathlib import Path
from math import hypot
import heapq
p=Path('demo/cache')
p.mkdir(exist_ok=True,parents=True)
w=np.asarray(Image.open('data/w.tif'))==80
depth=nd.distance_transform_edt(w)
cost=.19+6/(depth+.44)
cost[~w]=34
# The upper confluence to the triple junction. Z south.
def path(start,end):
 x,z=start;k,l=end
 best={start:0}
 parent={}
 Q=[(0,start)]
 while Q:
    d,a=heapq.heappop(Q)
    if d>best[a]:continue
    if a==end:break
    x,z=a
    for i,j in [(0,1),(1,0),(0,-1),(-1,0),(1,1),(1,-1),(-1,-1),(-1,1)]:
        v=x+i;u=z+j
        if not (-1199<u<1199 and -1399<v<1399):continue
        b=(v,u)
        e=d+(1.4142 if i*j else 1)*cost[u+1200,v+1400]
        if e<best.get(b,1e20):
            parent[b]=a
            best[b]=e
            heapq.heappush(Q,(e,b))
 rc=[end]
 while rc[-1]!=start:rc.append(parent[rc[-1]])
 return np.array(rc[::-1])
r=path((-1017,1051),(1100,-1052))
x,z=r.T
print('non-water samples',r[~w[z+1200,x+1400]])
# Preserve classified water. Restore a narrow continuous thread under crossings.
for i,j in r:
 if depth[j+1200,i+1400]<2:
    w[1199+j:1202+j,1399+i:1402+i]=1
s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(r,axis=0),axis=1))]
print('length',s[-1]*.03,'km','added',(w&(depth==0)).sum())
t=np.arange(0,s[-1],1.)
r=np.stack([np.interp(t,s,y) for y in r.T],axis=1)
np.savez(p/'river.npz',wet=w,route=r)
print(np.column_stack((t[::140],r[::140])).astype(int))
