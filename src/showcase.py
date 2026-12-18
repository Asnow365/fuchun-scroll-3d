"""The river, through the eyes of a traveller from the gorge to the open reaches."""
from views import *
from math import sin,cos,pi
import math
out=Path('media')
out.mkdir(exist_ok=True)
P=Path(os.getenv('P','.'))
B={
'Spring':[-958,3.28,1036,55,2.21,.157,8,.09,2.52,.129,1.48],
'Gorge':[-746,8,731,126,2.26,.218,5,.08,2.32,.162,1.52],
'Bridge':[-838,1.49,775,15.5,.77,.171,5,.06,.93,.116,1.46],
'Pines':[-610,1.59,285,12,.18,.158,8,.115,.27,.13,1.51],
'Fans':[-602,2.72,296,32,-1.37,.281,9,.12,-1.25,.12,1.5],
'Flat':[-100,4.8,-240,147,1.13,.346,6,.16,1.25,.15,1.55],
'Sampan':[-78,1.36,-235,14,1.49,.134,6,.13,1.67,.119,1.55],
'First':[-111,1.92,-213,21,.24,.172,7,.107,.09,.118,1.48],
'Landing':[-107,1.15,-209,8.9,.635,.132,7,.195,1.04,.129,1.53],
'Village':[-113,1.45,-216,10,.03,.14,8,.147,.28,.15,1.44],
'Mountains':[358,4.9,-739,149,2.59,.23,6,.226,2.67,.098,1.54],
'Late':[-84,2.15,-239,38,1.12,.162,5,.40,1.4,.088,1.46],
'Lights':[-111,1.85,-213,21,.17,.14,7,.813,.442,.137,1.43],
'Moon':[-958,3.04,1036,55,2.21,.131,9,.87,2.43,.112,1.49],
}
# Duration, yaw, dolly, tilt, lateral travel. One world and one light model.
shots=[
('Spring',4,.092,.116,-.038,3.5),
('Bridge',3,-.124,.118,-.028,.89),
('Gorge',3,.084,.085,-.045,8.6),
('Pines',3,.099,-.093,.021,-.83),
('Flat',3,-.112,.065,-.054,8.7),
('Sampan',3,-.118,.066,-.025,1.1),
('First',7,.113,-.113,-.031,.94),
('Moon',4,-.096,-.128,.019,-4.9)]
def lens(name,t,angle,zoom,tilt,travel,u,seconds):
 p=B[name].copy()
 k=u*2-1;k=(1.16-.16*k*k)*k
 p[0]+=cos(p[4])*k*travel;p[2]-=sin(p[4])*k*travel
 p[4]+=angle*k;p[3]*=1-zoom*k;p[5]+=tilt*k;p[6]=seconds+5
 if name=='First':
    p[7]=.135+.725*u*u*(3-2*u)
    p[8]=.258+.13*u;p[9]=.105+.016*u
    p[0]=-111+.71*k;p[2]=-212.48-.15*k;p[3]=20.22+1.29*k;p[4]=.196+.096*k;p[5]=.169-.042*k
 if name=='Lights':p[7]=.36+.493*(u*u*(3-2*u))
 return p
def sheet():
    d=open_city(768,336)
    sheet=Image.new('RGB',(3*416,184*len(shots)))
    t=0
    for y,sh in enumerate(shots):
        for x,u in enumerate([0,.5,1]):
            im=Image.fromarray(d(lens(*sh,u,t+u*sh[1])))
            sheet.paste(im.resize((414,181),Image.Resampling.LANCZOS),(416*x,184*y))
        t+=sh[1]
    sheet.save(P/'checks/cine.jpg',quality=94)
def gallery():
    d=open_city(2992,1309)
    for name in B:
        view=Image.fromarray(d(B[name]))
        view.resize((2560,1120),Image.Resampling.LANCZOS).save(out/(name+'.jpg'),quality=94,subsampling=0)
        print(name,flush=True)
def movie():
    w,h=1536,672
    d=open_city(w,h)
    cfg=['ffmpeg','-nostdin','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r','24','-i','-','-i','demo/river.wav','-map','0:v','-map','1:a','-c:v','libx264','-pix_fmt','yuv420p','-preset','veryfast','-crf','16','-threads','2','-maxrate','10000k','-bufsize','13000k','-af','volume=-1dB','-c:a','aac','-b:a','192k','-movflags','+faststart','-metadata','title=富春山居图 · 一江入墨','Fuchun.mp4']
    enc=subprocess.Popen(cfg,stdin=subprocess.PIPE)
    start=time.time();j=0
    for sh in shots:
        n=sh[1]*24
        for k in range(n):
            cam=lens(*sh,(k+.5)/n,j/24)
            if j%48==0:print(j,round(time.time()-start,2),sh[0],flush=True)
            img=d(cam,lens(*sh,(k+1)/n,(j+.5)/24))
            enc.stdin.write(img.tobytes());j+=1
    enc.stdin.close()
    assert enc.wait()==0 and j==720
    print('film',time.time()-start,flush=True)
if __name__=='__main__':globals()[sys.argv[1]]()
