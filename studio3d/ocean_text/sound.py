"""Original score + sound design for the ocean-floor Reel. Everything is synthesised here."""
import numpy as np, soundfile as sf, json
from scipy.signal import butter, sosfilt, fftconvolve
SR=48000; DUR=46.267; N=int(SR*DUR); rng=np.random.default_rng(5)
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
# ------------------------------------------------ music: D minor, 100 bpm (beat .6 s)
B=.6
def pad(ms,d,cut=900,g=1):
    t=tt(d);o=np.zeros((len(t),2))
    for m in ms:
        for c,dt in ((0,-.06),(1,.07),(0,.02),(1,-.03)):
            f=hz(m+dt);p=(f*t+rng.random())%1; o[:,c]+=2*p-1
    o=filt(o,hi=cut,o=4)/len(ms)*.35; return o*env(d,.35,.5)[:,None]*g
# (start, chord, cutoff, gain)
CH=[(0,[38,50,57,62],700,1),(3.58,[38,53,57,62],900,.9),(7,[34,53,58,62],1500,1),(9.45,[33,52,57,61],1700,1.1),(10.62,[38,50,57,65],520,1.1),(13.1,[34,46,53,62],420,1.1),(15.5,[38,50,57,62,69],1700,1.25),
    (19.42,[34,53,58,65],1200,.9),(23.28,[41,53,60,65,69],2600,1.1),(26.2,[36,52,60,67],2800,1.1),(29.2,[38,50,56,62],700,.9),(32.0,[37,49,56,61],600,.8),(35.86,[34,53,58,62,65],1700,1.1),(38.35,[36,55,60,64],1900,1.1),
    (39.62,[41,57,60,65],1500,1),(41.0,[38,50],350,.8),(42.28,[38,50,57],480,.9),(44.3,[38,50,57,62],700,1)]
for i,(s,c,f,g) in enumerate(CH):
    e=CH[i+1][0] if i+1<len(CH) else DUR
    put(M,pad(c,e-s+.45,f,g),s-.12,.34)
    r=c[0]; t=tt(e-s+.1); put(M,np.tanh(1.5*np.sin(2*np.pi*hz(r)*t))*env(e-s+.1,.03,.12),s,.17)
# plucked arpeggio that speeds the story up; silent in the drops
def pluck(m,br): t=tt(.42);f=hz(m);return (np.sin(2*np.pi*f*t)+.45*br*np.sin(4*np.pi*f*t)+.25*br*np.sin(6*np.pi*f*t))*np.exp(-t*(11-3*br))*np.clip(t/.002,0,1)
def chord(t):
    c=CH[0]
    for x in CH:
        if x[0]<=t+.01:c=x
    return c[1][1:]
def arp(a,b,step,g,br,pat=(0,2,1,3,2,1)):
    k=0;t=a
    while t<b-.02:
        c=chord(t);m=c[pat[k%len(pat)]%len(c)]+12; put(M,pluck(m,br),t,g*(1 if k%4==0 else .72),.55*np.sin(k*1.7)); k+=1;t+=step
arp(3.6,7,.3,.10,.4);arp(7,9.4,.15,.10,.7);arp(17.4,19.4,.3,.09,.5);arp(19.45,23.25,.3,.11,.7);arp(23.3,29.1,.15,.12,1);arp(35.9,39.6,.15,.11,.8);arp(39.65,40.95,.3,.10,.6);arp(44.0,46.2,.3,.07,.3)
# drums
def kick(): t=tt(.32);ph=2*np.pi*np.cumsum(46+120*np.exp(-t*34))/SR;return np.tanh(1.8*np.sin(ph))*np.exp(-t*10)
def hat(): return filt(noise(.05),7500)*np.exp(-tt(.05)*85)
def snap(): d=.16;return filt(noise(d),900,5200)*np.exp(-tt(d)*28)
K=[];
def beat(a,b,g=1,hats=True,sn=True):
    k=0;t=a
    while t<b-.02:
        put(M,kick(),t,.40*g);K.append(t)
        if hats: put(M,hat(),t+B/2,.10*g,.25); put(M,hat(),t+B*.75,.05*g,-.3)
        if sn and k%2: put(M,snap(),t,.15*g)
        k+=1;t+=B
beat(3.6,6.8,.7,True,False);beat(7,9.2,.8);beat(17.3,19.3,.85);beat(19.45,23.2,.9);beat(23.3,29.1,1);beat(35.9,39.5,.95)
def heart(t,g=.5):
    for dt,k in ((0,1),(.19,.65)): x=tt(.3);put(M,np.sin(2*np.pi*np.cumsum(38+40*np.exp(-x*30))/SR)*np.exp(-x*13),t+dt,g*k)
for t in (.05,1.25,2.45,11.2,12.4,13.6,14.8,31.9,33.1,34.0,42.9,44.1,45.3): heart(t)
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
put(X,boom(),0,.55); put(X,bubbles(1.6,14),.1,.12)
put(X,sweep(.7,3000,250,.35),3.3,.32)
put(X,tick(1500,.09),5.10,.5); put(X,sweep(.35,500,2600,.5),5.12,.22); put(X,bell(81,.9),5.16,.12)       # send
put(X,riser(.75),5.9,.18); put(X,sweep(1.0,400,5200,.35),6.5,.38); put(X,bell(88,1.6,2,.8),6.15,.10)       # to light
put(X,sweep(1.3,3500,300,.6),8.9,.22); put(X,riser(1.05),9.45,.30); put(X,splash(),10.5,.85); put(X,boom(2.4,80,30),10.55,.65); put(X,bubbles(2.6,46),10.6,.22)
def whale():
    d=2.0;t=tt(d);f=175+70*np.sin(np.pi*t/d)**2+6*np.sin(2*np.pi*4.5*t);return (np.sin(2*np.pi*np.cumsum(f)/SR)+.35*np.sin(4*np.pi*np.cumsum(f)/SR))*np.sin(np.pi*t/d)**1.5
put(X,whale(),11.0,.22,-.3)
u=tt(4.9)/4.9;put(X,filt(noise(4.9),hi=130,o=4)*6*u*np.clip((1-u)*12,0,1),10.7,.20)                          # pressure
for i,t in enumerate(np.linspace(11.2,14.9,16)): put(X,tick(900-i*25,.05),t,.10)                              # depth counter
put(X,riser(.9),15.4,.26); put(X,boom(2.6,110,32),16.42,.9); put(X,filt(noise(.5),200,2500)*np.exp(-tt(.5)*12),16.42,.35); put(X,bell(74,2.4),16.45,.13)
put(X,sweep(.45,400,3000,.6),17.9,.24); put(X,boom(.8,120,50,20),18.25,.32)                                   # hose
put(X,sweep(.6,600,4200,.5),19.2,.26)
for t,f in ((19.7,700),(19.95,900),(20.2,1150),(20.45,1500)): put(X,tick(f,.12),t,.42); put(X,filt(noise(.09),900,4000)*np.exp(-tt(.09)*45),t,.30)
put(X,bell(86,2.2,3.5,1),21.4,.12); put(X,riser(1.0),22.35,.30); put(X,boom(1.6,120,42),23.3,.6)
for t in (23.6,24.35,25.05): put(X,sweep(.55,3800,500,.4),t-.18,.32); put(X,boom(.5,140,60,25),t,.30)
put(X,riser(.6),25.3,.2); put(X,boom(2,110,38),25.95,.6); put(X,bell(77,2),25.95,.12)
put(X,riser(.8),28.45,.28); put(X,sweep(.8,2600,200,.2),29.15,.28)
put(X,zap(),30.98,.42); put(X,boom(.9,120,45),30.98,.45)
for i,t in enumerate((31.3,31.55,31.8,32.0)): put(X,np.tanh(2*np.sin(2*np.pi*hz(28+i%2)*tt(.2)))*env(.2,.01,.09),t,.24)   # shark
put(X,boom(.6,150,60,25),32.62,.55); put(X,tick(500,.12),32.62,.5)                                            # stamp
put(X,sweep(.6,700,3200,.5),33.3,.2); put(X,sweep(.55,3800,300,.85),34.4,.36)
put(X,clang(),34.93,.55); put(X,boom(2.4,100,28),34.93,1.0); put(X,zap(.4),34.95,.3); put(X,powerdown(),35.0,.32)
put(X,sweep(.7,300,2600,.5),35.75,.22); put(X,tick(1300,.09),36.3,.35); put(X,sweep(1.4,500,5500,.92),37.0,.24); put(X,ping(),38.35,.26); put(X,boom(1,110,45),38.35,.35)
put(X,sweep(.5,2400,300,.4),39.4,.22)
def snapstr(): t=tt(.5);return np.sin(2*np.pi*np.cumsum(900*np.exp(-t*6)+90)/SR)*np.exp(-t*11)+filt(noise(.5),2500)*np.exp(-t*60)*.8
put(X,snapstr(),41.0,.55); put(X,sweep(1.15,2800,160,.8),41.05,.36); put(X,splash(),42.12,.5); put(X,boom(2.4,80,28),42.15,.75)
put(X,bubbles(3.4,22),42.4,.12); put(X,riser(1.1),45.1,.14)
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
