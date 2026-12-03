import numpy as np, wave, json, sys
SR=24000
def env(n,a=0.005,d=0.2):
    t=np.arange(n)/SR; return np.minimum(t/a,1)*np.exp(-t/d)
def lp(x,k): 
    return np.convolve(x,np.ones(k)/k,mode='same')
def whoosh(dur=0.55):
    n=int(dur*SR); r=np.random.RandomState(1).randn(n); t=np.linspace(0,1,n)
    s=r-lp(r,int(6+60*(1-t.mean())))  # highpass-ish noise
    sweep=np.sin(np.pi*t)**2
    y=(lp(r,8)*0.5+ (r-lp(r,40))*0.6)*sweep
    return y*0.35
def hit():
    n=int(0.45*SR); t=np.arange(n)/SR
    f=90*np.exp(-t*9)+45
    return np.sin(2*np.pi*np.cumsum(f)/SR)*env(n,0.002,0.12)*0.7
def pop():
    n=int(0.12*SR); t=np.arange(n)/SR
    return np.sin(2*np.pi*(700+900*t*8)*t)*env(n,0.002,0.03)*0.35
def tick():
    n=int(0.06*SR); t=np.arange(n)/SR
    return np.sin(2*np.pi*1800*t)*env(n,0.001,0.012)*0.25
def riser(dur=1.4):
    n=int(dur*SR); t=np.linspace(0,1,n); r=np.random.RandomState(2).randn(n)
    return (r-lp(r,20))*t**2*0.25+np.sin(2*np.pi*np.cumsum(200+1200*t**2)/SR)*t**3*0.15
def build(bounds,total,out,pops=()):
    y=np.zeros(int((total+1)*SR))
    def add(s,at):
        i=int(at*SR); 
        if i<0: return
        y[i:i+len(s)]+=s[:len(y)-i]
    last=len(bounds)-1
    for k,(a,b) in enumerate(bounds):
        if k>0: add(whoosh(),a-0.15)
        add(pop(),a+0.15+0.0); add(tick(),a+0.45)
        if k==last-1: add(riser(),b-1.3)
        if k==last: add(hit(),a+0.1)
    for p in pops: add(pop(),p)
    y=y/max(1,np.abs(y).max())*0.8
    w=wave.open(out,'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y*32767).astype('<i2').tobytes()); w.close()
if __name__=='__main__':
    b=json.load(open(sys.argv[1])); build(b,b[-1][1],sys.argv[2])
