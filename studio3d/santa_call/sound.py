"""Original score + sound design for the Santa tracker Reel. Everything is synthesised here."""
import numpy as np, soundfile as sf, json
from scipy.signal import butter, sosfilt, fftconvolve
SR=48000; DUR=43.4; N=int(SR*DUR); rng=np.random.default_rng(5)
M=np.zeros((N,2)); X=np.zeros((N,2))              # music bus, effects bus
def tt(d): return np.arange(int(d*SR))/SR
def filt(x,lo=None,hi=None,o=2):
    if lo and hi: s=butter(o,[lo,hi],'band',fs=SR,output='sos')
    elif lo: s=butter(o,lo,'high',fs=SR,output='sos')
    else: s=butter(o,hi,'low',fs=SR,output='sos')
    return sosfilt(s,x,axis=0)
def put(b,x,t,g=1,pan=0):
    i=int(t*SR)
    if x.ndim==1: x=np.stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)],1)*1.2
    if i<0: x=x[-i:]; i=0
    n=min(len(x),N-i)
    if n>0: b[i:i+n]+=x[:n]*g
def env(d,a,r): t=tt(d); return np.clip(t/a,0,1)*np.clip((d-t)/r,0,1)
hz=lambda m:440*2**((m-69)/12)
noise=lambda d:rng.standard_normal(int(d*SR))
# moving low-pass / band noise, for whooshes
def sweep(d,f0,f1,peak=.6,q=.7):
    t=tt(d);u=t/d;f=f0*(f1/f0)**u;x=noise(d);lo=bp=0.;y=np.empty_like(x);k=2*np.sin(np.pi*np.minimum(f,SR/7)/SR)
    for i in range(len(x)):
        lo+=k[i]*bp; hp=x[i]-lo-q*bp; bp+=k[i]*hp; y[i]=bp
    e=np.where(u<peak,(u/peak)**2.2,np.clip((1-u)/(1-peak),0,1)**1.6)
    y=y*e; return y/np.abs(y).max()*1.25
def boom(d=2.2,f0=95,f1=34,k=9): t=tt(d); ph=2*np.pi*np.cumsum(f1+(f0-f1)*np.exp(-t*k))/SR; return np.tanh(1.6*np.sin(ph))*np.exp(-t*2.3)*np.clip(t/.002,0,1)
def bell(m,d=2.2,r=3.01,ix=1.6): t=tt(d);f=hz(m); return np.sin(2*np.pi*f*t+ix*np.exp(-t*5)*np.sin(2*np.pi*f*r*t))*np.exp(-t*2.6)*np.clip(t/.003,0,1)
def tick(f=2600,d=.06): t=tt(d); return np.sin(2*np.pi*f*t)*np.exp(-t*90)+.3*filt(noise(d),3000)*np.exp(-t*160)
# ------------------------------------------------ music: war room tension, then an original sleigh-bell theme, 120 bpm
B=.5
def pad(ms,d,cut=900,g=1):
    t=tt(d);o=np.zeros((len(t),2))
    for m in ms:
        for c,dt in ((0,-.06),(1,.07),(0,.02),(1,-.03)):
            f=hz(m+dt);p=(f*t+rng.random())%1; o[:,c]+=2*p-1
    o=filt(o,hi=cut,o=4)/len(ms)*.35; return o*env(d,.3,.45)[:,None]*g
CH=[(0,[38,50,53,57],520,1),(4.2,[34,53,58,62],800,.9),(6.15,[38,53,57,62],1100,.9),(8.94,[36,52,55,60],1300,.95),(11.4,[38,50,56,62],600,1),(15.0,[37,49,55,58],700,1.1),(17.15,[34,53,58,65],900,.9),(19.6,[36,55,60,64],1400,1),
    (22.05,[41,57,60,65,69],2600,1.2),(23.6,[36,55,60,64,67],2600,1.1),(25.1,[38,57,62,65,69],2600,1.2),(26.3,[34,58,62,65,70],2600,1.1),(27.38,[36,55,60,67],1500,1),(29.2,[38,50,57,62],800,1),(30.6,[34,46,53,58],1000,1.1),
    (32.1,[33,45,52,57],700,1),(33.1,[41,57,60,65,69],2200,1.1),(34.0,[38,57,62,65],2200,1.1),(35.9,[34,58,62,65],2400,1.1),(37.78,[36,55,60,64],900,.8),(40.1,[38,50,53,57],600,1)]
for i,(s0,c,f,g) in enumerate(CH):
    e=CH[i+1][0] if i+1<len(CH) else DUR
    put(M,pad(c,e-s0+.4,f,g),s0-.1,.33); t=tt(e-s0+.1); put(M,np.tanh(1.5*np.sin(2*np.pi*hz(c[0])*t))*env(e-s0+.1,.03,.12),s0,.17)
def chord(t):
    c=CH[0]
    for x in CH:
        if x[0]<=t+.01:c=x
    return c[1][1:]
def celesta(m,d=1.1): t=tt(d);f=hz(m);return (np.sin(2*np.pi*f*t)+.35*np.sin(2*np.pi*f*4*t)*np.exp(-t*9)+.2*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*14))*np.exp(-t*4.2)*np.clip(t/.002,0,1)
def pizz(m): t=tt(.3);f=hz(m);return (np.sin(2*np.pi*f*t)+.5*np.sin(4*np.pi*f*t)+.2*np.sin(6*np.pi*f*t))*np.exp(-t*15)*np.clip(t/.002,0,1)
def arp(a,b,step,g,fn,oc=12,pat=(0,2,1,3,2,1)):
    k=0;t=a
    while t<b-.02: c=chord(t);put(M,fn(c[pat[k%len(pat)]%len(c)]+oc),t,g*(1 if k%4==0 else .7),.55*np.sin(k*1.7));k+=1;t+=step
arp(4.2,6.1,.25,.13,pizz);arp(6.2,8.9,.25,.13,pizz);arp(8.95,11.3,.125,.11,pizz);arp(17.5,21.8,.25,.10,celesta,24);arp(22.1,25.0,.125,.10,celesta,24);arp(25.1,27.3,.125,.11,celesta,24);arp(27.4,29.1,.25,.10,celesta,24);arp(33.15,33.95,.125,.10,celesta,24);arp(34.05,37.7,.125,.10,celesta,24);arp(37.8,40.0,.25,.09,celesta,24)
# short original tune over the flight
for t,m in ((22.1,77),(22.6,81),(23.1,84),(23.6,79),(24.1,76),(24.6,79),(25.1,81),(25.35,81),(25.6,86),(26.1,84),(26.35,82),(26.6,77),(27.1,79)): put(M,celesta(m,1.5),t,.16,.15);put(M,celesta(m-12,1.5),t,.10,-.15)
def kick(): t=tt(.32);ph=2*np.pi*np.cumsum(46+120*np.exp(-t*34))/SR;return np.tanh(1.8*np.sin(ph))*np.exp(-t*10)
def bells(): 
    d=.13;t=tt(d);x=sum(np.sin(2*np.pi*f*t+rng.random()*6) for f in (5230,6120,7040,7890,9130,10400));return (x*.10+.35*filt(noise(d),6000))*np.exp(-t*30)
def snap(): d=.16;return filt(noise(d),900,5200)*np.exp(-tt(d)*28)
K=[]
def beat(a,b,g=1,sl=True,sn=True):
    k=0;t=a
    while t<b-.02:
        put(M,kick(),t,.40*g);K.append(t)
        if sl:
            for j,v in ((0,1),(.25,.6),(.125,.3),(.375,.35)): put(M,bells(),t+j,.22*g*v,.2*(-1)**k)
        if sn and k%2: put(M,snap(),t,.14*g)
        k+=1;t+=B
beat(6.2,8.8,.7,False);beat(8.95,11.2,.8,False);beat(22.1,24.95,.95);beat(25.1,27.2,1);beat(27.4,29.1,.7,True,False);beat(34.05,37.6,1)
def heart(t,g=.5):
    for dt,k in ((0,1),(.19,.65)): x=tt(.3);put(M,np.sin(2*np.pi*np.cumsum(38+40*np.exp(-x*30))/SR)*np.exp(-x*13),t+dt,g*k)
for t in (.05,1.05,2.05,3.05,11.5,12.5,13.5,14.5,15.5,16.5,29.3,30.3,31.3,32.3,40.3,41.3,42.3): heart(t)
def tock(f): t=tt(.05);return np.sin(2*np.pi*f*t)*np.exp(-t*110)
for i in range(16): put(M,tock(1150 if i%2 else 900),12.0+i*.25,.10)
# ------------------------------------------------ effects
def riser(d): u=tt(d)/d;return (sweep(d,250,6500,.96)*.9+.16*np.sin(2*np.pi*np.cumsum(180*(5**u))/SR)*u**2.5)
def splash():
    d=1.5;t=tt(d);x=filt(noise(d),300,7500)*np.exp(-t*4.2)+filt(noise(d),hi=260)*np.exp(-t*5)*2.2; return x*np.clip(t/.004,0,1)*.6
def bubbles(d,n):
    o=np.zeros(int(d*SR))
    for _ in range(n):
        L=.05+rng.random()*.09;t=tt(L);f=350+rng.random()*1100;b=np.sin(2*np.pi*np.cumsum(f*(1+t/L*.9))/SR)*np.sin(np.pi*t/L)**2;i=int(rng.random()**1.4*(len(o)-len(b)));o[i:i+len(b)]+=b*(.2+.6*rng.random())
    return o
def clang():
    d=2.8;t=tt(d);o=sum(a*np.sin(2*np.pi*f*t)*np.exp(-t*k) for f,a,k in ((142,1,2.2),(311,.8,2.6),(466,.6,3.2),(823,.55,4),(1290,.4,5.5),(2110,.3,8),(3370,.2,12)));return o*.35*np.clip(t/.001,0,1)+filt(noise(d),1500)*np.exp(-t*40)*.6
def zap(d=.55):
    t=tt(d);g=(rng.random(int(d*90)+1)>.45).repeat(SR//90+1)[:len(t)];return filt(noise(d),1800)*g*np.exp(-t*5)*.8+.3*np.sign(np.sin(2*np.pi*100*t))*g*np.exp(-t*6)
def powerdown(d=1.1): t=tt(d);return np.tanh(1.3*np.sin(2*np.pi*np.cumsum(30+230*np.exp(-t*3.2))/SR))*np.exp(-t*1.6)
def ping(): return bell(86,1.4,2,.5)*.55+np.pad(bell(93,1.3,2,.5)*.5,(int(.1*SR),0))[:int(1.4*SR)]

def phone_ring(d):      # two brass gongs struck about 22 times a second, like an electromechanical bell
    n=int((d+.9)*SR);o=np.zeros(n);h=tt(.5);p1=sum(a*np.sin(2*np.pi*f*h)*np.exp(-h*k) for f,a,k in ((1180,.8,9),(2360,.5,11),(3410,.45,13),(5120,.25,18)));p2=sum(a*np.sin(2*np.pi*f*h)*np.exp(-h*k) for f,a,k in ((1395,.8,9),(2790,.5,11),(4030,.45,13),(6050,.25,18)))
    for i in range(int(d*22)): j=int((i/22+.003*rng.random())*SR);q=p2 if i%2 else p1;o[j:j+len(q)]+=q[:n-j]*(.85+.3*rng.random())
    return o*.32
def dial(d): 
    o=np.zeros(int(d*SR));
    for i in range(int(d*19)): j=int(i/19*SR);x=tick(2100+300*(i%2),.03);o[j:j+len(x)]+=x[:len(o)-j]
    return o
def jetfly(d=2.0): t=tt(d);x=filt(noise(d),90,2600);return x/np.abs(x).max()*np.exp(-((t-d*.5)/(d*.2))**2)
for a,b in ((0,1.25),(2.35,3.6),(40.75,42.0),(42.35,43.35)): put(X,phone_ring(b-a),a,.36)
put(X,boom(),0,.5);put(X,sweep(.4,2600,400,.3),4.05,.2);put(X,tick(420,.1),4.24,.6);put(X,tick(300,.12),4.3,.4);put(X,bubbles(.25,3),4.72,.3);put(X,bell(81,.9),4.76,.14)
put(X,sweep(.65,900,3800,.8),6.1,.34);put(X,filt(noise(.3),500,5000)*np.exp(-tt(.3)*14),6.72,.22)
for i in range(7): put(X,tick(1300+i*90,.05),8.98+i*.045,.22);put(X,tick(1000+i*90,.05),9.2+i*.045,.2)
for i in range(4): put(X,bell(76+i*2,.5,2,.6),9.45+i*.07,.09)
for i in range(3): put(X,np.tanh(2*np.sin(2*np.pi*hz(40-i)*tt(.16)))*env(.16,.005,.08),9.95+i*.12,.26)
put(X,sweep(.5,2400,300,.4),11.2,.24);put(X,bubbles(.25,3),11.62,.3);put(X,tick(300,.12),13.55,.5);put(X,sweep(1.2,300,2600,.7),13.7,.26)
for t in (15.0,15.55,16.1,16.65): put(X,np.sin(2*np.pi*620*tt(.22))*env(.22,.01,.1),t,.17)
put(X,boom(1.6,90,36),15.05,.5)
def chalk(d): t=tt(d);return filt(noise(d),2400,6500)*(.45+.55*np.abs(np.sin(2*np.pi*3.3*t)))*env(d,.05,.15)
put(X,sweep(.6,2200,300,.4),17.0,.2);put(X,chalk(2.4),18.3,.16);put(X,riser(1.6),20.45,.36);put(X,boom(2.6,110,32),22.05,.95);put(X,bell(89,2.6),22.08,.16);put(X,bell(93,2.6),22.16,.12);put(X,sweep(1.0,5200,700,.15),22.05,.34)
put(X,sweep(1.0,600,3000,.55),24.2,.36);put(X,sweep(.5,3000,400,.4),24.95,.26)
put(X,jetfly(1.7),25.5,.42,-.5);put(X,jetfly(1.7),25.75,.38,.5);put(X,bell(84,1.6),26.35,.13);put(X,boom(1.2,120,45),26.35,.45)
def sonar(): t=tt(1.5);return np.sin(2*np.pi*1244*t)*np.exp(-t*3.6)*np.clip(t/.004,0,1)
put(X,sonar(),27.45,.24);put(X,sonar(),28.45,.2);put(X,sweep(1.7,350,900,.5),27.4,.14)
put(X,sweep(.6,2600,300,.35),29.1,.24);put(X,boom(2,70,30),29.2,.4);put(X,filt(noise(1.6),60,700)*env(1.6,.3,.6),30.35,.24);put(X,sonar(),30.55,.18);put(X,riser(.75),31.4,.34)
put(X,sweep(.95,4200,260,.12),32.1,.36)
for t in (32.5,32.62,32.74,32.86,32.98): put(X,tick(1900,.06),t,.3)
put(X,sweep(.4,700,3600,.7),33.05,.24);put(X,bell(93,2.2),33.15,.2);put(X,bell(88,2.2),33.22,.13)
put(X,boom(1.6,110,40),34.0,.5);put(X,phone_ring(2.9),34.1,.09,-.7);put(X,phone_ring(2.7),34.35,.08,.7);put(X,phone_ring(2.3),34.6,.07,0)
for i,t in enumerate(np.linspace(34.95,36.85,22)): put(X,tick(1000+i*45,.04),t,.13)
put(X,boom(2,110,38),36.9,.55);put(X,bell(81,2),36.9,.14);put(X,sweep(.5,2400,300,.4),37.55,.26)
put(X,dial(.75),37.95,.34);put(X,dial(.9),38.85,.4);put(X,tick(500,.1),39.75,.5);put(X,riser(1.0),39.75,.16)
# ------------------------------------------------ space, ducking, mix
irn=int(2.0*SR);ir=rng.standard_normal((irn,2))*np.exp(-np.arange(irn)/SR*3.0)[:,None];ir=filt(filt(ir,hi=4200),180);ir/=np.sqrt((ir**2).sum(0))
def rev(b,g): return b+g*np.stack([fftconvolve(b[:,c],ir[:,c])[:N] for c in (0,1)],1)
M=filt(rev(M,.35),28);X=filt(rev(X,.30),28)
V,_=sf.read('voice.wav');V=V if V.ndim==1 else V.mean(1);V=np.pad(V,(0,max(0,N-len(V))))[:N]
V=filt(V,75);V=V+.22*filt(V,3200);V/=np.abs(V).max();V=np.tanh(1.5*V)/np.tanh(1.5)
e=np.sqrt(np.maximum(sosfilt(butter(1,5,fs=SR,output='sos'),V**2),0));duck=np.clip(e/.13,0,1);duck=np.maximum(duck,np.roll(duck,int(-.06*SR)))
kd=np.ones(N)
for k in K:
    i=int(k*SR);n=min(int(.22*SR),N-i);kd[i:i+n]=np.minimum(kd[i:i+n],.6+.4*np.arange(n)/n)
rmsv=np.sqrt((V[e>.03]**2).mean())
mix=V[:,None]*(.16/rmsv)*np.ones(2)+M*(1-.50*duck)[:,None]*kd[:,None]*.70+X*(1-.35*duck)[:,None]*.8
mix[-int(.05*SR):]*=np.linspace(1,0,int(.05*SR))[:,None]
print('voice/music dB',20*np.log10((.16)/np.sqrt((((M*(1-.5*duck)[:,None]*.62)[e>.03])**2).mean())),'peak',np.abs(mix).max())
sf.write('mix_raw.wav',np.tanh(mix*.9),SR,subtype='FLOAT')
import sys
if 'levels' in sys.argv:
    db=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-6)
    v=V*(.16/rmsv);m=(M*(1-.5*duck)[:,None]*kd[:,None]*.7);x=(X*(1-.35*duck)[:,None]*.8)
    print('t  voice music fx mix')
    for s in range(0,46,1): a=slice(s*SR,(s+1)*SR);print(s,*(round(db(q[a])) for q in (v,m,x,mix)),end=' | ')
