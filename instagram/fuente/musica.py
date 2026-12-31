import numpy as np,wave,sys
SR=44100;D=38.0;n=int(SR*D);b=.5;rng=np.random.default_rng(5)
bus={k:np.zeros((n+SR*4,2)) for k in('uke','mel','dr','ba')}
def put(k,y,t,g,pan=0):
    i=max(0,int(t*SR));Z=bus[k];y=y[:len(Z)-i];Z[i:i+len(y),0]+=y*g*(1-pan)**.5;Z[i:i+len(y),1]+=y*g*(1+pan)**.5
f=lambda m:440*2**((m-69)/12);T=lambda d:np.arange(int(d*SR))/SR
C={}
def ks(m,d=1.1,br=.5):
    if (m,d) in C:return C[m,d]
    p=SR/f(m);N=int(p);x=rng.uniform(-1,1,N);x=(x+np.roll(x,1))/2;out=[];
    for _ in range(int(d*SR/N)+1):
        out.append(x);x=.994*(br*x+(1-br)*np.roll(x,1))
    y=np.concatenate(out)[:int(d*SR)];y=y*np.linspace(1,0,len(y))**1.5
    q=np.arange(int(len(y)*(f(m)*N/SR)))/(f(m)*N/SR)  # afina
    y=np.interp(q[q<len(y)-1],np.arange(len(y)),y);C[m,d]=y;return y
def bell(m,d=1.2):
    t=T(d);return (np.sin(2*np.pi*f(m)*t)*np.exp(-t*5)+.4*np.sin(2*np.pi*f(m)*4*t)*np.exp(-t*14))*np.minimum(1,t/.002)
def silb(m,d):
    t=T(d);vb=1+.006*np.sin(2*np.pi*5.5*t)*np.minimum(1,t/.15);y=np.sin(2*np.pi*np.cumsum(f(m)*vb*(1-.03*np.exp(-t*40)))/SR);return y*np.minimum(1,t/.03)*np.minimum(1,(d-t)/.05)
def nz(d,k,at,dc):
    t=T(d);x=rng.normal(size=len(t));y=x-np.convolve(x,np.ones(k)/k,'same');return y*np.minimum(1,t/at)*np.exp(-np.maximum(0,t-at)*dc)
def clap():
    y=np.zeros(int(.25*SR))
    for o in(0,.011,.022):
        z=nz(.2,16,.001,60 if o<.02 else 22);i=int(o*SR);y[i:i+len(z)]+=z
    return np.convolve(y,np.ones(4)/4,'same')
def kick():
    t=T(.28);return np.sin(2*np.pi*np.cumsum(50+90*np.exp(-t*38))/SR)*np.exp(-t*13)
# ukelele: C G Am F, rasgueo abajo, abajo-arriba, arriba-abajo-arriba
CH=[([67,72,76,84-0],36),([67,74,79,71],43),([69,72,76,81],45),([65,69,72,77],41)]
CH=[(sorted(c),r) for c,r in CH]
ST=[(0,0,1),(1,0,.8),(1.5,1,.55),(2.5,1,.65),(3,0,.85),(3.5,1,.55)]
ME=[[(0,79,1),(1,76,.5),(1.5,79,.5),(2,84,1.5),(3.5,83,.5)],[(0,83,1),(1,79,.5),(1.5,74,.5),(2,79,2)],[(0,81,1),(1,76,.5),(1.5,81,.5),(2,84,1),(3,83,.5),(3.5,81,.5)],[(0,81,.5),(.5,79,.5),(1,77,1),(2,79,.5),(2.5,81,.5),(3,83,1)]]
K=kick();CL=[clap() for _ in range(4)]
for q in range(19):
    t0=q*2.;c,r=CH[q%4]
    if q==18:
        c,r=CH[0]
        for i,m in enumerate(c):put('uke',ks(m,2.0),t0+i*.03,.5,(i-1.5)*.15)
        for i,m in enumerate((84,88,91,96)):put('mel',bell(m,2),t0+i*.06,.22)
        put('dr',K,t0,.9);put('dr',CL[0],t0,.3);put('ba',np.sin(2*np.pi*f(36)*T(1.6))*np.exp(-T(1.6)*2),t0,.5);break
    for p,up,g in ST:
        for i,m in enumerate(c[::-1] if up else c):put('uke',ks(m,.9 if g>.7 else .5),t0+p*b+i*.011+(.02 if p%1 else 0),.42*g,(i-1.5)*.18)
    soft=q==14 # respiro cuando se presenta el autor
    for p in range(4):
        if t0+p*b>=3 and not soft:
            put('dr',K,t0+p*b,.75);
            bn=(r,r+7)[p%2];put('ba',(np.sin(2*np.pi*f(bn)*T(.4))+.25*np.sin(4*np.pi*f(bn)*T(.4)))*np.exp(-T(.4)*5)*np.minimum(1,T(.4)/.006),t0+p*b,.5)
        if p%2:put('dr',CL[(q+p)%4],t0+p*b,.3)
        if t0+p*b>=3:
            put('dr',nz(.06,5,.006,60),t0+p*b,.05,.3);put('dr',nz(.06,5,.006,60),t0+p*b+.25+.02,.1,.3)
    if q>=2:
        for p,m,d in ME[q%4]:
            put('mel',bell(m),t0+p*b,.16,-.2)
            if q in(4,5,6,7,10,11,12,13,16,17):put('mel',silb(m,d*b*.92),t0+p*b,.075,.15)
for i in range(11):put('mel',bell([72,74,76,79,81,84,86,88,91,93,96][i]),3.5+i*.125,.17,(i-5)*.08)
for t in(15.7,17.7):put('dr',nz(.5,9,.3,18),t,.14)
for i in range(8):put('mel',bell([76,79,81,84,86,88,91,96][i]),21+i*.125,.14)
M=sum(bus.values())[:n];M/=abs(M).max()
V=np.zeros(n);novoz=len(sys.argv)>1
if not novoz:
  for i,t in enumerate([.3,3.35,8.3,11.3,14.3,20.2,24.95,29.15,33.2]):
    w=wave.open(f'voz/l{i:02}.wav');y=np.frombuffer(w.readframes(w.getnframes()),'<i2')/32768;sr=w.getframerate()
    y=np.interp(np.arange(int(len(y)*SR/sr))*sr/SR,np.arange(len(y)),y);y*=.1/np.sqrt(np.mean(y**2));a=int(t*SR);V[a:a+len(y)]+=y;print(i,t,round(t+len(y)/SR,2))
e=(abs(V)>.01).astype(float);c=np.cumsum(np.insert(e,0,0));w=SR//3;ix=np.arange(n);e=np.clip((c[np.minimum(n,ix+w)]-c[np.maximum(0,ix-w)])/w*2,0,1)
fade=np.minimum(1,(D-ix/SR)/.8)
X=M*(.62-.40*e)[:,None]*fade[:,None]+V[:,None]*1.5
o=e>.9
if not novoz:print('voz/musica dB',round(20*np.log10(np.sqrt(np.mean((V[o]*1.5)**2))/np.sqrt(np.mean((M[o]*.22)**2))),1))
X=np.tanh(X);w=wave.open('b.wav' if novoz else 'a.wav','wb');w.setparams((2,2,SR,0,'NONE',''));w.writeframes((X*32000).astype('<i2').tobytes())
