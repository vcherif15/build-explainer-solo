"""Makes every sound effect from maths, so there is nothing to download or license. sfx.py [folder]"""
import numpy as np,wave,os,sys
SR=44100; R=np.random.default_rng(3); D=sys.argv[1] if len(sys.argv)>1 else 'sfx'; os.makedirs(D,exist_ok=True); T=lambda s:np.arange(round(s*SR))/SR; noise=lambda s:R.standard_normal(round(s*SR))
def band(x,lo,hi):
    F=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); return np.fft.irfft(F/(1+(lo/np.maximum(f,1))**4)/(1+(f/hi)**4),len(x))
def env(n,a,d): t=np.arange(n)/SR; return np.minimum(1,t/max(a,1e-4))*np.exp(-np.maximum(0,t-a)/d)
def tone(f,s,ph=0): return np.sin(2*np.pi*np.cumsum(np.broadcast_to(f,round(s*SR)))/SR+ph)
def room(x,s=.35,m=.22): n=noise(s)*np.exp(-T(s)/(s/4)); N=len(x)+len(n); return np.concatenate([x,np.zeros(len(n))])+m*band(np.fft.irfft(np.fft.rfft(x,N)*np.fft.rfft(n,N),N),150,5000)/8
def sweep(s,f0,f1,q=.5):
    x=noise(s); n=len(x); o=np.zeros(n); w=2048; h=w//2; W=np.hanning(w); f=np.fft.rfftfreq(w,1/SR)+1
    for i in range(0,n-w,h): c=f0*(f1/f0)**(i/n); o[i:i+w]+=np.fft.irfft(np.fft.rfft(x[i:i+w]*W)*np.exp(-(np.log(f/c)/q)**2),w)
    return o
def grains(s,n,f,fn): x=np.zeros(round(s*SR)+SR); [x.__setitem__(slice(i,i+len(g)),x[i:i+len(g)]+g) for k in range(n) for g in[fn(k)] for i in[int(f(k)*SR)]]; return x
S={}
S['thud']=room(tone(95*np.exp(-T(.5)*9)+42,.5)*env(22050,.002,.11)+.5*band(noise(.5),80,1400)*env(22050,.001,.035))
S['bigthud']=room(tone(70*np.exp(-T(1.2)*5)+30,1.2)*env(52920,.003,.30)+.45*band(noise(1.2),50,700)*env(52920,.002,.12),.9,.4)
S['splash']=room(band(noise(1.3),350,7500)*(env(57330,.012,.16)+.35*env(57330,.10,.33))+.5*band(noise(1.3),90,500)*env(57330,.004,.09)+grains(.3,26,lambda k:.12+.7*R.random()**1.5,lambda k:.16*tone(500+1500*R.random()+900*T(.05),.05)*np.hanning(2205))[:57330],.3,.15)
S['bigsplash']=room(band(noise(2.6),120,5200)*(env(114660,.03,.35)+.5*env(114660,.25,.7))+.9*band(noise(2.6),40,240)*env(114660,.006,.22),.6,.3)
S['whoosh']=sweep(.9,260,2600)*np.hanning(39690)**1.4; S['whooshdown']=sweep(1.1,2400,220)*np.hanning(48510)**1.3
S['pop']=tone(420+900*(T(.09)/.09)**.6,.09)*np.hanning(3969)**.5; S['ding']=sum(a*tone(1320*m,1.4)*env(61740,.002,d) for m,a,d in((1,1,.4),(2.01,.4,.22),(2.99,.2,.12)))
S['hammer']=room(sum(a*tone(f,.6)*env(26460,.001,d) for f,a,d in((523,.5,.10),(1187,.4,.07),(2210,.3,.05),(3370,.2,.03)))+.8*band(noise(.6),200,4500)*env(26460,.001,.02)+tone(85,.6)*env(26460,.002,.08),.5,.35)
S['rocks']=grains(2.2,60,lambda k:2.2*R.random()**1.3,lambda k:(.25+.75*R.random())*band(noise(.16),120+500*R.random(),1800+1500*R.random())*env(7056,.001,.02+.03*R.random())); S['dig']=band(noise(1.1),250,3200)*np.hanning(48510)*(.5+.5*np.abs(band(noise(1.1),3,22))*3)
S['crack']=room(grains(.7,14,lambda k:.6*(k/14)**2,lambda k:R.random()*band(noise(.06),700,7000)*env(2646,.0005,.008))+.0,.4,.4); S['collapse']=np.concatenate([S['rocks'],np.zeros(SR)])[:3*SR]*.8+band(noise(3),30,260)*env(3*SR,.12,.8)*1.6
def eng(f,s): n=round(s*SR); j=1+.02*np.interp(np.arange(n),np.linspace(0,n,40),R.standard_normal(40)); p=np.cumsum(f*j)/SR; return sum(np.sin(2*np.pi*p*k+k)*a for k,a in((1,1),(2,.7),(3,.45),(4,.3),(6,.2)))+.5*band(noise(s),80,900)*(.6+.4*np.sin(2*np.pi*p))
S['engine']=band(eng(58,4),40,1300)*np.hanning(4*SR)**.4; S['carpass']=band(eng(np.linspace(105,78,round(2.6*SR)),2.6)*.5+band(noise(2.6),200,2600)*1.3,60,3000)*np.hanning(round(2.6*SR))**2.2; S['stall']=band(eng(np.linspace(62,16,round(1.8*SR)),1.8),25,900)*np.linspace(1,.1,round(1.8*SR))*(.6+.4*np.sign(np.sin(2*np.pi*np.cumsum(np.linspace(9,3,round(1.8*SR)))/SR)))
S['horn']=room(band(sum(np.tanh(3*tone(f,1.9)) for f in(98,123.5,147)),60,900)*np.minimum(1,np.minimum(T(1.9)/.12,(1.9-T(1.9))/.25)),1.2,.6); S['alarm']=tone(880,.9)*(np.sin(2*np.pi*3.4*T(.9))>0)*.6
S['bubbles']=grains(2,46,lambda k:2*R.random(),lambda k:(.3+.7*R.random())*(lambda d,f:tone(f*(1+1.2*T(d)/d),d)*np.hanning(round(d*SR)))(.05+.05*R.random(),250+650*R.random())); S['creak']=band(np.sign(tone(np.linspace(34,70,round(1.3*SR))*(1+.2*np.sin(9*T(1.3))),1.3)),350,2600)*np.hanning(round(1.3*SR)); S['riser']=(sweep(2,200,3500)*T(2)/2+.3*tone(110*2**(T(2)),2)*(T(2)/2)**2)
def loop(x,f=2.): n=int(f*SR); y=x[:-n].copy(); k=np.linspace(0,1,n); y[:n]=y[:n]*k**.5+x[-n:]*(1-k)**.5; return y
L=26; t=T(L); S['sea']=loop(band(noise(L),120,2400)*(.35+.35*np.sin(2*np.pi*t/6.5)**2+.3*np.sin(2*np.pi*t/9.1+1)**2)+.5*band(noise(L),40,220),2); S['wind']=loop(band(noise(L),180,900)*(.4+.6*np.interp(t,np.linspace(0,L,14),R.random(14))),2)
th=np.zeros(L*SR); [th.__setitem__(slice(i,i+4*SR),th[i:i+4*SR]+band(noise(4),25,210)*env(4*SR,.05,1.1)*6) for i in(int(.8*SR),round(9.5*SR),int(18*SR))]; S['storm']=loop(band(noise(L),700,9000)*.55+band(noise(L),90,600)*(.5+.4*np.sin(2*np.pi*t/5))+th,2); S['underwater']=loop(band(noise(L),40,320)*(.7+.3*np.sin(2*np.pi*t/7)),2); S['site']=loop(band(eng(44,L),40,500)*.5+band(noise(L),60,900)*.25,2)
for k,x in S.items():
    x=np.asarray(x,float); x=x/np.abs(x).max()*.92; m=min(len(x),int(.004*SR)); x[:m]*=np.linspace(0,1,m); x[-m:]*=np.linspace(1,0,m)
    w=wave.open(f'{D}/{k}.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype('<i2').tobytes()); w.close()
print(len(S),'sounds:',' '.join(S))
