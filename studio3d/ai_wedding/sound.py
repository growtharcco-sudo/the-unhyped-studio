"""Original score + sound design for the AI wedding Reel. Everything is synthesised here."""
import numpy as np, soundfile as sf, json
from scipy.signal import butter, sosfilt, fftconvolve
SR=48000; DUR=44.5667; N=int(SR*DUR); rng=np.random.default_rng(5)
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
# ------------------------------------------------ music: bouncy wedding pop in F, turns dark at 24.8 s
B=.5
def pad(ms,d,cut=900,g=1):
    t=tt(d);o=np.zeros((len(t),2))
    for m in ms:
        for c,dt in ((0,-.06),(1,.07),(0,.02),(1,-.03)):
            f=hz(m+dt);p=(f*t+rng.random())%1; o[:,c]+=2*p-1
    o=filt(o,hi=cut,o=4)/len(ms)*.35; return o*env(d,.3,.45)[:,None]*g

CH=[(0,[41,57,60,65],1500,1),(1,[36,55,60,64],1500,1),(2,[38,57,62,65],1500,1),(3,[34,58,62,65],1600,1),(4.77,[41,57,60,65,69],1900,1),(6,[36,55,60,64],1800,1),(7.3,[38,57,62,65],1200,1),(8.8,[34,53,58,62],1400,1),(10.2,[36,55,60,64],1800,1),
 (11.4,[41,57,60,65],1200,.9),(12.4,[38,57,62,65],1300,.9),(13.4,[34,58,62,65],2600,1.1),(14.0,[36,55,60,64,67],2600,1.1),(14.6,[41,57,60,65],800,1),(15.9,[34,53,58,62],1200,1.1),(17.2,[41,60,65,69,72],2600,1.2),(18.45,[38,57,62,65],1300,.9),(19.5,[41,57,60,65],1700,.9),(20.95,[36,55,60,64],1700,1),
 (22.75,[34,58,62,65],1900,1),(23.7,[36,55,60,64],2000,1),(24.82,[26,38],260,1.2),(26.65,[38,50,53,57],600,1),(28.4,[37,49,52,56],650,1.1),(29.6,[34,46,50,53],800,1),(31.15,[38,50],300,1.1),(33.85,[34,53,58,62],700,1),(35.7,[36,55,60,64],1300,1),(37.6,[41,57,60,65],1100,.8),(39.26,[38,50,53,57],600,.8),
 (39.95,[41,57,60,65,69],1500,1),(41.6,[38,50,57],500,1.1),(43.3,[36,55,60,64],1300,1)]
for i,(s0,c,f,g) in enumerate(CH):
    e=CH[i+1][0] if i+1<len(CH) else DUR
    put(M,pad(c,e-s0+.4,f,g),s0-.1,.33);t=tt(e-s0+.1);put(M,np.tanh(1.5*np.sin(2*np.pi*hz(c[0])*t))*env(e-s0+.1,.03,.12),s0,.17)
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
def heart(t,g=.5):
    for dt,k in ((0,1),(.19,.65)): x=tt(.3);put(M,np.sin(2*np.pi*np.cumsum(38+40*np.exp(-x*30))/SR)*np.exp(-x*13),t+dt,g*k)
def tock(f): t=tt(.05);return np.sin(2*np.pi*f*t)*np.exp(-t*110)

arp(0,4.7,.25,.12,pizz);arp(4.77,7.2,.25,.10,celesta,24);arp(7.3,11.3,.125,.11,pizz);arp(11.4,13.3,.25,.12,pizz);arp(13.4,14.5,.125,.12,celesta,24);arp(14.7,17.0,.25,.09,celesta,24);arp(17.2,18.4,.125,.11,celesta,24);arp(18.45,20.9,.25,.13,pizz);arp(22.75,24.7,.125,.10,celesta,24);arp(26.7,29.4,.25,.09,pizz,0);arp(37.7,39.2,.25,.10,celesta,24);arp(39.95,41.5,.25,.12,pizz);arp(43.4,44.4,.25,.11,pizz)
for t,m in ((0,77),(.5,81),(.75,79),(1.0,76),(1.5,79),(2.0,77),(2.5,74),(3.0,77),(3.5,82),(4.0,81),(4.77,84),(5.27,81),(5.77,79),(6.27,76),(17.2,84),(17.45,81),(17.7,84),(17.95,89),(22.8,82),(23.05,81),(23.3,77),(23.75,79),(24.0,76),(24.25,79),(40.0,77),(40.5,81),(40.75,79),(41.0,76)): put(M,celesta(m,1.4),t,.15,.15)
beat(.5,4.6,.75,False);beat(4.77,7.2,.8,True,False);beat(7.3,11.2,.95,False);beat(11.4,13.3,.6,False,False);beat(13.4,14.5,1.05);beat(17.2,18.4,.9);beat(18.45,20.9,.75,False);beat(22.75,24.6,.9);beat(40,41.4,.75,False)
for t in (25.1,25.9,26.8,27.8,28.8,29.8,30.6,31.3,32.2,33.1,34.0,35.0,36.0,41.7,42.6): heart(t)
for i in range(18): put(M,tock(1150 if i%2 else 900),26.7+i*.25,.09)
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

def chirp(a,b,d=.12): t=tt(d);return np.sin(2*np.pi*np.cumsum(a*(b/a)**(t/d))/SR)*np.sin(np.pi*t/d)**.7
def yay(t,n=5,g=.09):
    for i in range(n): put(X,chirp(700+rng.random()*700,1100+rng.random()*1200,.1+.08*rng.random()),t+rng.random()*.3,g,rng.random()*1.6-.8)
def alarm(d): t=tt(d);return np.tanh(2.2*np.sin(2*np.pi*np.cumsum(620+190*np.sin(2*np.pi*1.45*t))/SR))
put(X,bell(77,2.2),0,.16);put(X,bell(84,2),.12,.12);yay(.15);put(X,boom(1.2,120,45),2.3,.35);yay(4.15,7)
put(X,sweep(1.2,400,3200,.55),4.7,.28);put(X,bell(81,1.6),5.55,.1);put(X,sweep(.4,2600,400,.3),7.2,.22)
for i in range(46): put(X,bubbles(.2,1),7.7+i*.077,.2,rng.random()*1.6-.8)
for i in range(16): put(X,tick(1100+i*50,.04),9.65+i*.08,.13)
put(X,boom(1.6,110,40),10.9,.45)
for i in range(12): put(X,filt(noise(.16),1200,6000)*np.exp(-tt(.16)*22),11.8+i*.12,.13,.7*np.sin(i*2))
put(X,boom(1.2,120,45),13.4,.45);yay(13.5,8,.08)
put(X,riser(2.4),14.8,.3);put(X,sweep(.35,900,4200,.8),16.85,.22);put(X,boom(2,110,38),17.2,.6);put(X,bell(89,2.4),17.22,.16);put(X,bell(96,2),17.32,.09);put(X,chirp(900,1900,.2),17.75,.2);put(X,chirp(1300,2100,.16),18.0,.17)
put(X,sweep(.4,2400,500,.4),18.35,.18);put(X,sweep(.45,600,2600,.6),19.48,.3);put(X,tick(420,.12),19.9,.5);yay(20.3,4);put(X,sweep(.5,700,3400,.6),20.9,.32)
for i in range(5): put(X,bell(77+i*2,.7,2,.6),21.3+i*.12,.12)
put(X,sweep(.6,600,4000,.8),22.75,.34);put(X,filt(noise(.3),900,6000)*np.exp(-tt(.3)*14),23.36,.2);put(X,bell(84,1.8),23.6,.15);yay(23.7,6)
put(X,zap(.35),24.85,.3);put(X,boom(3,80,26),25.06,1.0)
def pdn(d=1.2): t=tt(d);return np.tanh(1.3*np.sin(2*np.pi*np.cumsum(30+260*np.exp(-t*3.2))/SR))*np.exp(-t*1.5)
put(X,pdn(),25.0,.34);put(X,sweep(1.4,200,1600,.9),25.2,.16)
put(X,sweep(1.3,400,2600,.8),27.4,.24);put(X,zap(.4),28.0,.18);put(X,boom(.8,150,55,22),28.47,.75);put(X,tick(480,.12),28.47,.5);put(X,sweep(1.4,1800,300,.4),29.4,.2)
AL=alarm(1.5)*env(1.5,.02,.12);put(X,AL,31.0,.15);put(X,filt(alarm(1.6),hi=420,o=4)*env(1.6,.1,.5),32.5,.10);put(X,sweep(.45,2600,350,.5),32.4,.26);put(X,boom(1,110,40),33.08,.5)
for i in range(3): put(X,pdn(.7),34.65+i*.2,.24,(-1)**i*.4);put(X,tick(700-i*70,.09),34.66+i*.2,.34);put(X,chirp(500+i*200,1000+i*300,.14),35.76+i*.2,.2)
put(X,boom(1.2,110,40),35.75,.45)
put(X,sweep(1.0,900,3000,.7),37.6,.15);put(X,filt(noise(.9),1500,7000)*np.exp(-tt(.9)*5),39.26,.22);put(X,boom(1.2,120,42),39.26,.5)
for i in range(14): put(X,tick(2300+rng.random()*1800,.05),39.3+rng.random()*.6,.14,rng.random()*1.6-.8)
put(X,bell(77,1.6),39.98,.12);put(X,sweep(.5,500,2600,.7),41.3,.3);put(X,boom(1.8,95,34),41.78,.7);put(X,filt(alarm(1.7),hi=520,o=4)*env(1.7,.08,.4),41.75,.11);put(X,sweep(.8,2600,500,.3),43.4,.2);put(X,riser(.9),43.6,.12)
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
    for s in range(0,44,1): a=slice(s*SR,(s+1)*SR);print(s,*(round(db(q[a])) for q in (v,m,x,mix)),end=' | ')
