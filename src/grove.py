"""Small models for the riverbanks of Dwelling in the Fuchun Mountains.

A positive y points up. The base of each trunk extends below its origin.
The irregular facets, open sprays and hanging leaves are all geometry.
Only the foliage gets the renderer's lightly wind-swept material (4).
"""
from watercity import *
from random import Random

_BARK=(0x433B34,0x544737,0x383433,0x393735,0x645345)
_LEAVES=(0x4C5140,0x464840,0x525348,0x64644F,0x363E3B,0x454A42)
_TEA=(0x837F62,0x908465,0x787655,0x726E59,0x616652)


def _shift(p,a,length,up=0):
    return p[0]+length*cos(a),p[1]+up,p[2]+length*sin(a)


def _stem(p,v,r,color,r2):
    beam(p,v,r,color,r2,3)


def _twig(p,v,r,color,angle,leaf=0):
    # An ink flick with a triangular cross section, tapering to a point.
    x,y,z=p
    dx,dy,dz=v[0]-x,v[1]-y,v[2]-z
    azimuth=atan2(dz,dx)
    c0,s0=cos(azimuth),sin(azimuth)
    length=sqrt(dx*dx+dy*dy+dz*dz)
    def end(t):
        w=r*sin(t)/length
        return (x-s0*r*cos(t)+c0*dy*w,
                y-(dx*c0+dz*s0)*w,
                z+c0*r*cos(t)+s0*dy*w)
    a,b,c=(end(angle+i*2*pi/3) for i in range(3))
    tri(a,b,v,color,leaf)
    tri(b,c,v,color,leaf)
    tri(c,a,v,color,leaf)


def _trunk(nodes,radii,bark):
    # Slightly projecting root flares break up the foot of the trunk.
    for i in range(3):
        _twig((0,.33,0),_shift((0,-.16,0),i*2.094,.50),.112,bark,i)
    for i in range(len(nodes)-1):
        _stem(nodes[i],nodes[i+1],radii[i],tint(bark,1+.029*i),radii[i+1])


def _patch(g,p,r,h,col,a,n):
    # Irregular pointed brush edges, shaded below, open towards the light.
    peak=_shift(p,a+.5,g.uniform(.05,.22)*r,h*.87)
    foot=_shift(p,a+2.2,r*.07,-.52*h)
    brim=[]
    for i in range(n):
        t=a+i*2*pi/n+g.uniform(-.22,.22)
        k=g.uniform(.64,.94) if i%2 else g.uniform(.92,1.17)
        brim.append((p[0]+r*k*cos(t),p[1]+g.uniform(-.16,.31)*h,p[2]+.83*r*k*sin(t)))
    for i,v in enumerate(brim):
        u=brim[i-1]
        tri(peak,v,u,tint(col,g.uniform(.90,1.31)),4)
        tri(foot,u,v,tint(col,g.uniform(.63,.91)),4)
    # Dark flecks hug the edges of a clump like the dots of a loaded brush.
    # Use a separate random stream so the branch layout is unchanged.
    if n>=6:
        k=Random(col+int(a*1e4))
        for i in range(0,n,2):
            v=brim[i]
            t=atan2(v[2]-p[2],v[0]-p[0])
            u=_shift(v,t,-r*.106,k.uniform(.18,.45)*h)
            r1=r*k.uniform(.29,.56)
            A=_shift(u,t,r1,h*.12);B=_shift(u,t+2,r1*.873,-.14*h)
            C=_shift(u,t-2,r1,-.11*h);D=_shift(u,t-.25,.11*r1,h*k.uniform(.38,.76))
            for b,c in ((A,B),(B,C),(C,A)):
                tri(b,c,D,tint(col,k.uniform(.72,1.51)),4)
                tri(c,b,p,tint(col,k.uniform(.60,.84)),4)
    return peak,brim


def _pine(g,j):
    bark=g.choice(_BARK)
    ink=g.choice((0x353C33,0x42483C,0x343837,0x393F3C,0x2B3332))
    h=g.uniform(4.08,5.34)
    lean=g.uniform(.16,.79)*(-1 if j%2 else 1)
    twist=g.uniform(-.18,.18)
    trunk=[(0,-.27,0),(lean*g.uniform(-.32,.29),g.uniform(.17,.30)*h,twist),
           (g.uniform(.34,.96)*lean,g.uniform(.37,.47)*h,-twist),
           (g.uniform(.13,.76)*lean,g.uniform(.55,.70)*h,.068),
           (g.uniform(.77,1.35)*lean,g.uniform(.79,.91)*h,-.10),(lean,h,twist)]
    _trunk(trunk,[.164,.137,.103,.09,.062,.031],bark)
    phase=g.uniform(-.61,.61)
    for i in range(8):
        a=phase+i*2.4+g.uniform(-.25,.29)
        if i<7:
            p=trunk[2+i//3]
            r=(1.19-i*.081)*g.uniform(.79,1.07)
            if i==0:a+=pi if cos(a)*lean>0 else 0
            k=_shift(p,a+g.uniform(-.48,.45),.60*r,g.uniform(-.26,.16))
            end=_shift(k,a,.43*r,g.uniform(.17,.48)+.08*(i%3))
            _stem(p,k,.075,bark,.051)
            _stem(k,end,.052,bark,.024)
        else:
            end=trunk[-1]
        hue=tint(ink,g.uniform(.93,1.17))
        size=g.uniform(.476,.69)
        peak,brim=_patch(g,end,size,size*g.uniform(.36,.54),hue,a,7)
        # Lower pad and little upward strokes on the crown.
        small=_shift(end,a+(-1 if i%2 else 1)*1.35,.48*size,.085)
        _patch(g,small,.72*size,.28*size,tint(hue,1.24),a+.24,5)
        for k in (0,1,3,4,6):
            v=brim[k]
            t=atan2(v[2]-end[2],v[0]-end[0])
            tip=_shift(v,t,g.uniform(.08,.216),g.uniform(-.044,.141))
            tri(v,_shift(end,t+.34,.50*size,.06),tip,tint(hue,g.uniform(.85,1.55)),4)


def _round(g,j):
    # Uneven, layered clumps of dots leave gaps around the main boughs.
    h=g.uniform(3.94,4.99)
    bark=g.choice(_BARK)
    wash=g.choice(_LEAVES+_TEA[:2])
    d=g.uniform(-.49,.49)
    nodes=[(0,-.27,0),(.12-d*.24,h*.265,.065),(d*.53,h*.52,-.097),
           (d-.132,h*.705,.18),(d,h,.055)]
    _trunk(nodes,[.169,.128,.105,.079,.023],bark)
    for i in range(7):
        a=2.40*i+.13*j
        if i<6:
            root=nodes[1+i//3]
            knee=_shift(root,a-.24,g.uniform(.41,.67),h*.256)
            tip=_shift(knee,a,g.uniform(.32,.67),g.uniform(.40,.91))
            _stem(root,knee,.088,bark,.048)
            _stem(knee,tip,.05,bark,.026)
        else:tip=nodes[-1]
        r=g.uniform(.52,.73)
        col=tint(wash,g.uniform(.74,1.07))
        peak,brim=_patch(g,tip,r,.72*r,col,a,7)
        for k in (-1,1):
            v=_shift(tip,a+k*1.69,.61*r,g.uniform(.14,.40)*r)
            _patch(g,v,.65*r,.49*r,tint(col,g.uniform(.88,1.17)),a-k*.34,5)


def _bare(g,j):
    # Deer-antler branches, bark rendered in angular strokes.
    bark=g.choice(_BARK)
    h=g.uniform(4.13,5.17)
    lean=g.uniform(-.61,.64)
    trunk=[(0,-.27,0),(.17,.245*h,-.11),(-.12,.45*h,.138),
           (lean*.52,.66*h,-.118),(lean,.86*h,.06)]
    _trunk(trunk,[.147,.121,.094,.063,.042],bark)
    for i in range(9):
        p=trunk[1+i//3] if i!=8 else trunk[-1]
        a=i*2.37+j*1.33+g.uniform(-.65,.65)
        r=g.uniform(.64,1.17) if i!=8 else .46
        v=_shift(p,a-.24,.5*r,g.uniform(.32,.71))
        u=_shift(v,a+.17,.50*r,g.uniform(.19,.66))
        hue=tint(bark,g.uniform(.82,1.28))
        _stem(p,v,.061,hue,.043)
        _stem(v,u,.044,hue,.023)
        for k in [-1,1]:
            b=a+g.uniform(.5,1.15)*k
            base=v if k<0 else u
            q0=_shift(base,b,g.uniform(.19,.36),g.uniform(.21,.46))
            _stem(base,q0,.031,hue,.017)
            _twig(q0,_shift(q0,b-.61,.21,g.uniform(.13,.42)),.017,hue,b)
            _twig(q0,_shift(q0,b+.39,.11,g.uniform(.32,.46)),.016,hue,b)
        if i==0:_twig(u,_shift(u,a-.1,.35,.10),.025,hue,a)


def _bamboo(g,j):
    # Four jointed culms carrying tilted, double-sided blade sprays.
    wash=g.choice(_LEAVES)
    for i in range(4):
        a=i*2.4+j*.77
        h=g.uniform(3.37,5.22) if i!=0 else g.uniform(4.61,5.41)
        s=g.uniform(.31,.46)
        d=g.uniform(.23,.82)
        trunk=[]
        for k in range(4):
            v=k/3
            x,y,z=_shift((0,-.27+v*(h+.27),0),a,s+d*v**1.49)
            trunk.append((x+.18*v**2,y,z))
        for k in range(3):
            _stem(trunk[k],trunk[k+1],.061-.013*k,tint(wash,.68+.10*k),.054-.013*k)
        for k in range(5):
            p=trunk[1+k//2]
            b=a+k*2.28 if k<4 else a+g.uniform(-.49,.49)
            v=_shift(p,b,g.uniform(.23,.45) if k<4 else .118,g.uniform(.061,.37))
            _twig(p,v,.031,tint(wash,.73),b)
            for m in range(5):
                angle=b+(m-2)*.63
                length=g.uniform(.31,.67)
                start=_shift(v,angle,length*.46,g.uniform(-.04,.11))
                tip=_shift(start,angle,.53*length,-g.uniform(.12,.45))
                q(v,_shift(start,angle+pi/2,.07),tip,_shift(start,angle-pi/2,.04),
                  tint(wash,g.uniform(.80,1.64)),4)


def _willow(g,j):
    h=g.uniform(3.99,5.22)
    bark=g.choice(_BARK)
    lean=g.uniform(.16,.5)
    nodes=[(0,-.28,0),(-lean*.48,.31*h,-.16),(.51*lean,.59*h,-.042),(lean,h,.18)]
    _trunk(nodes,[.178,.135,.093,.035],bark)
    wash=g.choice(_TEA)
    for i in range(6):
        angle=2.4*i+j*.63
        if i<5:
            base=nodes[1+i//3]
            elbow=_shift(base,angle+.19,.38,h*.18)
            tip=_shift(elbow,angle-.13,g.uniform(.27,.69),g.uniform(.42,.98))
            _stem(base,elbow,.082,bark,.052)
            _stem(elbow,tip,.052,bark,.021)
        else:tip=nodes[-1]
        col=tint(wash,g.uniform(.77,1.06))
        peak,brim=_patch(g,tip,.56,.316,col,angle,6)
        for k,v in enumerate(brim):
            a=angle+k*2*pi/6
            length=min(v[1]-.39,g.uniform(.87,3.24))
            knee=_shift(v,a,g.uniform(.09,.38),-length*.31)
            tail=(knee[0]+.098,knee[1]-.41*length,knee[2]+.077)
            pend=(tail[0]+.17,v[1]-length,tail[2]+.074)
            c=tint(col,g.uniform(.81,1.31))
            # Slim folded ribbons, with dabs of lighter wet ink at the knees.
            offset=a+1.18
            top=_shift(v,offset,.132,-.035)
            side=_shift(knee,offset,.119)
            bottom=_shift(tail,offset,.072)
            q(v,top,side,knee,c,4)
            q(knee,side,bottom,tail,tint(c,.91),4)
            tri(tail,bottom,pend,tint(c,.78),4)
            if k%2==0:
                tri(v,knee,_shift(knee,offset+2.116,.16,-.32*length),tint(c,1.24),4)


_KINDS={'pine':_pine,'round':_round,'bare':_bare,'bamboo':_bamboo,'willow':_willow}


def tree(kind,j):
    """Append one tree. Variant seeds never consume the scene's random stream."""
    _KINDS[kind](Random(431+(int(j)+1)*219+sum(map(ord,kind))),int(j))


def stone(j):
    g=Random(1627+int(j)*341)
    col=g.choice((0x797767,0x736D62,0x675E52,0x655F59,0x575651,0x727263))
    a=g.uniform(0,pi)
    for index,(r,h) in enumerate(((.51,g.uniform(.53,.89)),(.307,.369),(.226,.30))):
        b=a+index*2.28
        p=_shift((0,-.13,0),b,0 if not index else .417)
        top=_shift(p,b+.19,.37*r,h+.13)
        sides=6 if not index else 5
        prev=[]
        for i in range(sides):
            angle=b+i*2*pi/sides
            radius=g.uniform(.73,1.12)*r
            low=_shift(p,angle,radius)
            notch=_shift(low,angle,-radius*g.uniform(-.12,.28),g.uniform(.16,.68)*h+.114)
            upper=_shift(top,angle,radius*g.uniform(.30,.76),g.uniform(-.14,.04)*h)
            prev.append((low,notch,upper))
        for i,(low,mid,upper) in enumerate(prev):
            u,m,v=prev[i-1]
            grey=tint(col,g.uniform(.74,1.13))
            q(u,low,mid,m,grey)
            tri(m,mid,upper,tint(grey,1.11))
            tri(m,upper,v,tint(grey,1.28))
            tri(top,v,upper,tint(grey,1.52))


def reeds(j):
    g=Random(5719+int(j)*233)
    for k in range(7):
        a=k*2.4+.22*j
        p=_shift((0,-.14,0),a,.36*sqrt(k/6))
        col=g.choice(_TEA+_LEAVES)
        for m in range(3):
            angle=a+m*2.1
            h=g.uniform(.38,.85)
            mid=_shift(p,angle,.103,h*.79)
            v=_shift(mid,angle,.184,h*.21)
            q(p,_shift(mid,angle-1.57,.046),v,_shift(mid,angle+1.57,.033),col,4)
        if not k%2:
            b=_shift(p,a,.09,g.uniform(.74,.99))
            tip=_shift(b,a,.069,.163)
            _twig(p,b,.033,col,a)
            _twig(b,tip,.06,g.choice((0xB29973,0xAE9470,0x938666)),a,4)
