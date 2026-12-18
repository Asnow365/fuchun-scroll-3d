from craft import *
import craft, shutil
from ground import height,H,wet,sites
from ground import DT,route,detail
import bridges,grove
from collections import Counter
from scipy.spatial import cKDTree
folder=Path('demo/cache')
folder.mkdir(exist_ok=True,parents=True)
R.seed(137)
rng=np.random.default_rng(234)
library={};objects=[];cast=[];stops=[];anchors=[];foot=[];plants=[];docks=[]
def consume():
    space()
    fs=np.zeros(len(allFaces),DT)
    fs['p']=np.float32([f[:3] for f in allFaces])
    col=np.uint32([f[3] for f in allFaces])
    fs['color']=(col[:,None]>>[16,8,0])&255
    fs['id']=[f[4] for f in allFaces]
    allFaces.clear()
    a,b,c=fs['p'].transpose(1,0,2)
    return fs[np.linalg.norm(np.cross(b-a,c-a),axis=1)>1e-7]
def define(key,f,*args):
    if key not in library:
        assert not allFaces
        space();f(*args);library[key]=consume()
def place(key,x,y,z,a=0,s=1,kind='set'):
    objects.append((key,x,y,z,a,s,kind))
def prepare():
    for kind in ['house','hut','pavilion','tower']:
        for j in range(5):define(kind+str(j),building,kind,j)
    for kind in ['willow','round','pine','bare','bamboo']:
        for j in range(10):define(kind+str(j),grove.tree,kind,j)
    for j in range(10):define('guest'+str(j),actor,j)
    for j in range(8):define('boat'+str(j),junk,j>=4,j%4)
    for j in range(6):
        define('stone'+str(j),grove.stone,j)
        define('reed'+str(j),grove.reeds,j)
    for j in range(3):define('duck'+str(j),teal,j)

def xy(x,z,a,i,j):return x+i*cos(a)-j*sin(a),z+i*sin(a)+j*cos(a)
def clear(x,z,r,ls):
    return all((x-u)**2+(z-v)**2>(rr+r)**2 for u,v,rr in ls)
def person_at(x,y,z,a,s,j=None):
    if j is None:j=R.randrange(8)
    place('guest'+str(j),x,y,z,a,s,'people')

def support(x,z,y,s,a):
    space(x,z,a)
    for k in [-1.55,0,1.55]:
        for m in [-1.11,1.11]:
            u,v=xy(x,z,a,k*s,m*s)
            h=height(u,v)-.24*s
            beam((k*s,h,m*s),(k*s,y,m*s),.128*s,wood,n=4)
        beam((k*s,y-.159*s,-1.31*s),(k*s,y-.159*s,1.31*s),.115*s,wood)
    space()
def lodge(number,x,z,s,a,kind):
    
    best=None;score=1e4
    def search(rad,count):
        nonlocal score,best
        for i in range(count):
            d=rad*sqrt(i/count)
            u,v=xy(x,z,i*2.39996,d,0)
            if height(u,v)<.065 or not clear(u,v,2.18*s,foot) or not clear(u,v,2.17*s,stops):continue
            heights=[height(*xy(u,v,a,dx*s,dz*s)) for dx in [-1.76,-.9,0,.9,1.76] for dz in [-1.27,0,1.27]]
            lo,hi=min(heights),max(heights)
            if lo<.04 or hi-lo>s*1.24:continue
            effort=d*.146+(hi-lo)*.94
            if effort<score:
                score=effort;best=(u,v,lo,hi)
            if effort<d*.146+.02:break
    search(11,124)
    if not best:search(25,521)
    assert best is not None,(number,kind,x,z)
    x,z,lo,hi=best
    foot.append((x,z,s*2.23));y=hi+.135*s
    place(kind+str(number%5),x,y,z,a,s,'building')
    if y-lo>.69*s:support(x,z,y,s,a)
    else:
        space(x,z,a)
        box(0,lo-.24*s,0,3.58*s,y-lo+.24*s,2.57*s,0x99876a)
        space()
    return x,z

def trail(points,r):
    last=None
    for (x,z),(u,v) in zip(points,points[1:]):
        d=math.dist((x,z),(u,v))
        a=atan2(v-z,u-x)
        for t in np.linspace(0,d,max(3,int(d*4))):
            pts=[xy(x,z,a,t,k*r) for k in [-.5,.5]]
            pts=[(i,height(i,j)+.025,j) for i,j in pts]
            if min(p[1] for p in pts)<.052:last=None;continue
            if last:q(*last,*reversed(pts),0xcab998)
            last=pts
def save():
    np.savez(folder/'library.npz',**library)
    ship=0;out=folder/'land.bin'
    shutil.copyfile(folder/'t.bin',out)
    with out.open('ab') as stream:
        for key,x,y,z,a,s,k in objects:
            f=library[key].copy()
            c=cos(a);b=sin(a)
            f['p']=(f['p']@np.float32([[c,0,b],[0,1,0],[-b,0,c]]))*s+np.float32([x,y,z])
            if k=='people':
                f['g']=3+len(cast);cast.append((x,y,z,0.))
            if k=='boat':
                f['g']=1;f['uv'][:,:4]=[ship,round(x*10),round(z*10),round(a*1000)];ship+=1
            f.tofile(stream)
    np.asarray(cast,'<f4').tofile(folder/'actors.bin')
    print(Counter(i[-1] for i in objects),out.stat().st_size//56,'faces')
    (folder/'objects.json').write_text(json.dumps(objects))
    (folder/'stops.json').write_text(json.dumps([anchors,docks]))

def teal(j):
    plumage=[0x685b49,0x493f32,0xe2daca][j]
    bulb(0,.084,0,.295,.154,plumage,7,rz=.52)
    for s in (-1,1):
        bulb(-.034,.12,.095*s,.189,.092,0x393833,5,rz=.41)
    beam((.15,.14,0),(.206,.26,0),.073,plumage)
    bulb(.212,.27,0,.092,.094,0x343832 if j!=2 else plumage,6)
    bulb(.317,.25,0,.066,.025,0xc7834b,6,rz=.65)
    for i in (-1,1):tri((-.38,.21,.037*i),(-.2,.084,-.09*i),(-.16,.2,.096*i),plumage)

def crossed(j,x,z,a):
    def end(t):
        for d in np.arange(1,22,.1):
            u,v=xy(x,z,a,d*t,0)
            if height(u,v)>.084:
                return xy(x,z,a,(d+.58)*t,0)
        raise ValueError(j,x,z)
    assert height(x,z)==0
    r=end(-1);q=end(1);L=math.dist(r,q)
    h0=height(*r);h1=height(*q)
    print('Bridge',j,*[round(float(f),2) for f in [*r,*q,L,h0,h1]])
    assert 5.8<L<35 and min(h0,h1)>.06 and max(h0,h1)<1.26
    kind='wood'
    name='span'+str(j)
    define(name,bridges.bridge,L,h0,h1,kind)
    place(name,r[0],0,r[1],a,1,'bridge')
    anchors.append([r,q,h0,h1,kind])
    for d in np.arange(-.3,L+.45,.5): stops.append((*xy(*r,a,d,0),.92))
    u,v=xy(*r,a,L*.428,.03)
    person_at(u,bridges.deck(L*.428,L,h0,h1,kind),v,a-pi/2,.84,[8,2,1,3,5,8][j])

def pier(j,x,z,a):
    # Begin on land, after a transect from the water.
    for d in np.arange(0,14,.1):
        u,v=xy(x,z,a,-d,0)
        if height(u,v)>.086:break
    else:raise ValueError(x,z)
    x,z=xy(u,v,a,-.65,0)
    L=min(d+.65+1.5,9.9)
    h=max(height(x,z)+.091,.42)
    print('Pier',j,*[round(float(f),2) for f in [x,z,L,h]])
    assert 4.85<L and h<.98
    name='pier'+str(j)
    define(name,bridges.pier,L,h,j%4)
    place(name,x,0,z,a,1,'set')
    docks.append((x,z,a,L,h))
    for d in np.arange(-.3,L+.45,.5): stops.append((*xy(x,z,a,d,0),1.34))
    u,v=xy(x,z,a,L-.91,0)
    person_at(u,h,v,a-pi/2,.91,[1,9,0,7,5,0,4,8][j])

# Groupings follow the order of the fragments, read from the right.
villas=[
 (-990,1034,1.4,'Hh'),(-935,1041,-2.53,'c'),(-846,932,1.23,'hHhc'),
 (-837,783,2.59,'cHhh'),(-845,766,-.13,'Hh'),(-752,720,-.44,'hcH'),(-598,573,1.1,'h'),
 (-546,455,.71,'Hhc'),(-535,474,2.14,'hHh'),(-601,298,-1.6,'hHcH'),(-612,277,.13,'hh'),
 (-532,13,-.45,'hHc'),(-543,35,-2.34,'Hh'),(-414,-5,-1.51,'cH'),
 (-291,-137,-1.21,'h'),(-231,-197,.32,'Hhc'),
 (-113,-216,.08,'cHhh'),(-94,-240,-.65,'hhH'),(-85,-246,-.74,'hHc'),(-48,-265,-1.06,'h'),
 (36,-407,-1.61,'h'),(126,-415,2,'hHc'),(140,-429,-.22,'Hh'),
 (219,-555,-1.42,'c'),(390,-742,1.5,'hH'),(422,-816,1.42,'cH'),
 (471,-806,2.82,'hHh'),(465,-829,.38,'Hhhc'),(518,-837,2.6,'h'),
 (691,-818,-2.14,'c'),(965,-968,1.21,'hh')]
def cluster():
    for x,z,a,names in villas:
        rooms=[]
        for j,ch in enumerate(names):
            u,v=xy(x,z,a,[0,-4.63,4.17,-1.5][j],[0,-1.18,-2.13,-5.8][j])
            kind={'c':'pavilion','H':'house','h':'hut'}[ch]
            rooms.append(lodge(len(rooms)+len(foot),u,v,un(.85,1.03),a+un(-.17,.17),kind))
        for u,v in rooms[1:]:trail([rooms[0],(u,v)],.73)
        if len(rooms)>1:
            for j in range(36):
                p,q=xy(*rooms[0],a+un(-1.43,1.43),0,un(2.45,4.25))
                if height(p,q)>.08 and clear(p,q,.54,foot+stops):
                    person_at(p,height(p,q),q,a+un(-1,1),un(.82,.94),pick([7,8,9,5,4,1,3]))
                    stops.append((p,q,.66))
                    break
    library['shore']=consume();place('shore',0,0,0)
    print('dwellings',len(foot))

def launch():
    # Isolated craft. The bunched dots under the pines are waterfowl.
    b=[(-955,1037,-.23,4),(-865,946,-1.6,2),(-778,764,-.6,1),(-609,568,-1.41,0),(-563,464,-.98,3),
       (-592,300,-1.37,2),(-586,205,1.5,1),(-464,34,-.58,5),(-347,-56,-.85,1),(-213,-195,-.28,2),
       (-112,-204,-.11,3),(-77,-235,-.85,2),(-50,-280,-.44,1),(69,-417,-.92,6),(206,-535,-.56,2),
       (353,-744,-1.36,2),(503,-853,-.3,0),(678,-808,-.36,3),(890,-955,-.64,0),(1000,-999,-.57,1)]
    spots=[]
    for j,(x,z,a,m) in enumerate(b):
        s=[1.12,1.04,1.09,1.01][j%4]
        for k in range(380):
            p,q=xy(x,z,k*2.4,sqrt(k)*.99,0)
            if not clear(p,q,s*3.8,stops+spots+foot):continue
            if all(height(*xy(p,q,a,u*s,v*s))==0 for u in np.arange(-3.8,4.21,.24) for v in [-1.21,0,1.21]):break
        else:raise ValueError(x,z)
        place('boat'+str(m),p,0.,q,a,s,'boat')
        spots.append((p,q,s*3.8))
    for x,z in [(-101,-211),(-64,-245),(-584,288),(-965,1030),(534,-841)]:
        for j in range(23):
            u,v=x+un(-5,5),z+un(-3,3)
            if clear(u,v,.48,stops+spots) and all(height(u+k,v+t)==0 for k in (-.55,.55) for t in (-.5,.5)):
                place('duck'+str(j%3),u,0,v,-.87+un(-.51,.63),un(.73,1.11),'bank')
                spots.append((u,v,.57))
    stops.extend(spots)

def forest():
    from scipy import ndimage
    from ground import tree
    from collections import defaultdict
    cells=defaultdict(list)
    def add(x,z,r):
        cells[(int(x//5),int(z//5))].append((x,z,r))
    for p in stops+foot:add(*p)
    def free(x,z,r):
        i,j=int(x//5),int(z//5)
        return all(clear(x,z,r,cells.get((k,l),())) for k in range(i-1,i+2) for l in range(j-1,j+2))
    def plant(x,z,k,s):
        # Leave unpainted windows between groups of pines for the roofs and pier.
        if -121<x<-101 and -219<z<-211:return
        if -618<x<-598 and 285<z<303 and x<-601 and z>291:return
        if -100<x<-84 and -247<z<-233 and z>-.73*(x+91)-242:return
        if -845<x<-834 and 773<z<789 and x>-841:return
        if not free(x,z,s*.8) or not detail(x,z):return
        y=height(x,z)
        if y<.07:return
        place(k+str(R.randrange(10)),x,y,z,un(-3.14,3.14),s,'tree')
        add(x,z,.72*s)
    for x,z,a,c in villas:
        for i in range(110):
            u,v=xy(x,z,a,un(-15,15),un(-14,7))
            k=pick(['pine','pine','round','bamboo','bare','willow' if i%2 else 'round'])
            if abs(v-z)<2 and i%4:continue
            plant(u,v,k,un(.61,1.14))
    # Small groups of dark treetops, spaced along both riverbanks.
    rim=(~wet)&ndimage.maximum_filter(wet,3)
    points=np.argwhere(rim)[:,::-1]-[1400,1200]
    dist=tree.query(points)[0]
    points=points[dist<25]
    for x,z in rng.permutation(points)[:519]:
        k=pick(['pine','pine','round','round','bare','bamboo','willow'])
        for _ in range(R.randint(3,10)):
            plant(x+un(-6,6),z+un(-7,7),k,un(.53,1.01))
    for x,z in rng.permutation(points)[:2300]:
        if not free(x,z,.29):continue
        k=pick(['stone','stone','reed'])
        place(k+str(R.randrange(6)),float(x),height(x,z)-.093,float(z),un(-3,3),un(.51,1.1),'bank')
        add(x,z,.26)

def main():
    prepare()
    for j,(x,z,a) in enumerate([(-838,774,-1.08),(-546,464,1.41),(-610,285,1.27),(-532,22,1.32),(133,-421,1.13),(471,-815,1.81)]):
        crossed(j,x,z,a)
    for j,args in enumerate([(-939,1033,-2.97),(-853,930,3.14),(-606,569,3.14),(-592,301,3.14),(-222,-191,1.56),(-107,-209,1.38),(-71,-239,.21),(414,-829,-1.69)]):
        pier(j,*args)
    cluster()
    launch()
    forest()
    save()
if __name__=='__main__':main()
