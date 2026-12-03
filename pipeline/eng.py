import sys, subprocess, math, re, random, json, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H,FPS=1080,1920,30
FB=os.environ.get('FONT_B','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')
FR=os.environ.get('FONT_R','/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')
_F={}
def font(sz,b=True):
    k=(sz,b)
    if k not in _F: _F[k]=ImageFont.truetype(FB if b else FR,sz)
    return _F[k]
BG=(10,18,38); ACC=(0,200,255); WH=(255,255,255); GR=(150,165,190); OR=(255,170,60); GN=(80,220,140); RD=(255,90,90); CARD=(20,40,80)
def clamp(x): return max(0.0,min(1.0,x))
def ease(x): x=clamp(x); return 1-(1-x)**3
def back(x):
    x=clamp(x); c1=1.70158; c3=c1+1
    return 1+c3*(x-1)**3+c1*(x-1)**2
# ---- background (tall, scrolls)
_BG=None
def bgimg():
    global _BG
    if _BG is None:
        TH=H+900
        a=np.zeros((TH,W,3),np.float32)
        y=np.linspace(0,1,TH)[:,None]
        a[:]=np.array(BG)+ (np.array([6,14,40])*y)[:,:,None].transpose(0,2,1).reshape(TH,1,3)*1
        im=Image.fromarray(a.clip(0,255).astype('uint8'))
        gl=Image.new('RGB',(W,TH),(0,0,0)); gd=ImageDraw.Draw(gl)
        for (cx,cy,r,c) in [(200,500,380,(0,90,140)),(900,1300,420,(60,30,120)),(300,2000,380,(0,80,110))]:
            gd.ellipse([cx-r,cy-r,cx+r,cy+r],fill=c)
        gl=gl.filter(ImageFilter.GaussianBlur(160))
        im=Image.fromarray(np.clip(np.asarray(im,np.float32)+np.asarray(gl,np.float32)*0.7,0,255).astype('uint8'))
        d=ImageDraw.Draw(im,'RGBA')
        for x in range(0,W+1,90): d.line([(x,0),(x,TH)],fill=(0,200,255,14),width=1)
        for yy in range(0,TH,90): d.line([(0,yy),(W,yy)],fill=(0,200,255,14),width=1)
        _BG=im
    return _BG
random.seed(7)
PART=[(random.uniform(0,W),random.uniform(0,H),random.uniform(2,5),random.uniform(20,70),random.uniform(0,6.28)) for _ in range(40)]
_BG2=None
def make_bg(tt):
    global _BG2
    if _BG2 is None:
        TW,TH=W+500,H+500
        y=np.linspace(0,1,TH)[:,None,None]
        base=np.array([6,12,28])*(1-y)+np.array([12,24,56])*y
        base=np.broadcast_to(base,(TH,TW,3)).astype(np.float32).copy()
        gl=Image.new('RGB',(TW,TH),(0,0,0)); gd=ImageDraw.Draw(gl)
        for (cx,cy,r,c) in [(300,500,520,(0,110,170)),(1000,1300,600,(70,40,150)),(500,2100,520,(0,90,130)),(1100,300,380,(0,60,110))]:
            gd.ellipse([cx-r,cy-r,cx+r,cy+r],fill=c)
        gl=np.asarray(gl.filter(ImageFilter.GaussianBlur(230)),np.float32)
        a=np.clip(base+gl*0.85,0,255)
        # vignette
        yy,xx=np.mgrid[0:TH,0:TW]; v=1-0.45*(((xx-TW/2)/(TW/2))**2+((yy-TH/2)/(TH/2))**2)/2
        a=a*np.clip(v,0.55,1)[:,:,None]
        _BG2=Image.fromarray(a.astype('uint8'))
        # soft light streaks layer
        st=Image.new('RGBA',(W,H),(0,0,0,0)); sd=ImageDraw.Draw(st)
        for k,(x,wd,al) in enumerate([(250,120,30),(700,200,22),(950,90,26)]):
            sd.polygon([(x,0),(x+wd,0),(x+wd-420,H),(x-420,H)],fill=(120,200,255,al))
        globals()['_STK']=st.filter(ImageFilter.GaussianBlur(60))
    ox=int(250+120*math.sin(tt*0.18)); oy=int(250+160*math.sin(tt*0.13+1))
    im=_BG2.crop((ox,oy,ox+W,oy+H)).convert('RGBA')
    sk=_STK; sh=int(80*math.sin(tt*0.25))
    im.alpha_composite(sk,(sh,0)) if sh>=0 else im.alpha_composite(sk.crop((-sh,0,W,H)),(0,0))
    # slow bokeh lights (large, blurred, soft)
    for k,(x,yv,r,v,ph) in enumerate(BOK):
        yy=(yv-tt*v)%(H+300)-150; xx=x+30*math.sin(tt*0.3+ph)
        sp=_bok(int(r),int(18+10*math.sin(tt*0.8+ph)))
        im.alpha_composite(sp,(int(xx-sp.width/2),int(yy-sp.height/2))) if 0<=xx-sp.width/2<W-sp.width and 0<=yy-sp.height/2<H-sp.height else None
    return im
def _bok(r,a):
    k=('bok',r,a//4)
    if k not in _S:
        sp=Image.new('RGBA',(4*r,4*r),(0,0,0,0)); ImageDraw.Draw(sp).ellipse([r,r,3*r,3*r],fill=(120,210,255,a)); _S[k]=sp.filter(ImageFilter.GaussianBlur(14))
    return _S[k]
BOK=[(random.uniform(0,W),random.uniform(0,H+300),random.uniform(30,90),random.uniform(8,22),random.uniform(0,6.28)) for _ in range(9)]
# ---- element sprites
_S={}
def sprite_text(s,sz,col,b=True,ar=True,glow=False):
    k=('t',s,sz,col,b,ar,glow)
    if k in _S: return _S[k]
    f=font(sz,b); kw=dict(direction='rtl',language='ar') if ar else {}
    tmp=ImageDraw.Draw(Image.new('RGBA',(4,4)))
    bb=tmp.textbbox((0,0),s,font=f,anchor='lt',**kw)
    pad=70 if glow else 12
    w=bb[2]-bb[0]+2*pad; h=bb[3]-bb[1]+2*pad
    im=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(im)
    pos=(pad-bb[0],pad-bb[1])
    if glow:
        g=Image.new('RGBA',(w,h),(0,0,0,0)); ImageDraw.Draw(g).text(pos,s,font=f,fill=col+(255,),anchor='lt',**kw)
        g=g.filter(ImageFilter.GaussianBlur(22)); im.alpha_composite(g); im.alpha_composite(g)
    else:
        sh=Image.new('RGBA',(w,h),(0,0,0,0)); ImageDraw.Draw(sh).text((pos[0],pos[1]+4),s,font=f,fill=(0,0,0,150),anchor='lt',**kw)
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4)))
    ImageDraw.Draw(im).text(pos,s,font=f,fill=col+(255,),anchor='lt',**kw)
    _S[k]=im; return im
def sprite_card(w,h,fill,edge=None):
    k=('c',w,h,fill,edge)
    if k in _S: return _S[k]
    pad=50; im=Image.new('RGBA',(w+2*pad,h+2*pad),(0,0,0,0)); 
    sh=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle([pad,pad+14,pad+w,pad+h+14],40,fill=(0,0,0,160))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(22)))
    d=ImageDraw.Draw(im)
    d.rounded_rectangle([pad,pad,pad+w,pad+h],36,fill=fill+(235,),outline=(edge or ACC)+(255,),width=3)
    hl=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(hl).rounded_rectangle([pad+4,pad+4,pad+w-4,pad+h*0.45],32,fill=(255,255,255,16))
    im.alpha_composite(hl)
    _S[k]=im; return im
class Scene:
    def __init__(s): s.im=Image.new('RGBA',(W,H),(0,0,0,0)); s.t=0
    def put(s,sp,cx,cy,delay=0,kind='pop',flt=0,sc=1.0,al=1.0):
        te=s.t-delay
        if te<=0: return
        if kind=='pop':
            k=back(te/0.45); a=clamp(te/0.2); scl=max(0.01,k)
            dy=0
        elif kind=='slide':
            e=ease(te/0.5); a=e; scl=1; dy=(1-e)*90
        elif kind=='fade':
            a=ease(te/0.5); scl=1; dy=0
        elif kind=='zoom':
            e=ease(te/0.6); a=clamp(te/0.25); scl=0.5+0.5*e; dy=0
        scl*=sc; a*=al
        if flt: dy+=flt*math.sin(s.t*2.2+cx*0.01)
        sp2=sp if abs(scl-1)<0.005 else sp.resize((max(1,int(sp.width*scl)),max(1,int(sp.height*scl))),Image.BILINEAR)
        if a<0.99:
            arr=sp2.copy(); al_=arr.getchannel('A').point(lambda v:int(v*a)); arr.putalpha(al_); sp2=arr
        s.im.alpha_composite(sp2,(int(cx-sp2.width/2),int(cy+dy-sp2.height/2)))
    def T(s,txt,sz,col,cx,cy,delay=0,kind='slide',ar=True,b=True,glow=False,flt=0,sc=1.0,anchor=None):
        sp=sprite_text(txt,sz,col,b,ar,glow)
        if anchor=='l': cx=cx+sp.width/2-70 if not glow else cx+sp.width/2-70
        s.put(sp,cx,cy,delay,kind,flt,sc)
    def L(s,txt,sz,col,cx,cy,delay=0,kind='slide',glow=False,flt=0,sc=1.0): s.T(txt,sz,col,cx,cy,delay,kind,False,True,glow,flt,sc)
    def card(s,x0,y0,x1,y1,fill=CARD,delay=0,edge=None,kind='pop',flt=0):
        s.put(sprite_card(x1-x0,y1-y0,fill,edge),(x0+x1)/2,(y0+y1)/2,delay,kind,flt)
    def bar(s,x,y,wmax,frac,col,h=70,delay=0,glow=False):
        te=s.t-delay
        if te<=0: return
        w=int(wmax*frac*ease(te/1.1))
        if w<4: return
        d=ImageDraw.Draw(s.im,'RGBA')
        if glow:
            g=Image.new('RGBA',(w+120,h+120),(0,0,0,0)); ImageDraw.Draw(g).rounded_rectangle([60,60,60+w,60+h],18,fill=col+(255,)); g=g.filter(ImageFilter.GaussianBlur(24))
            s.im.alpha_composite(g,(x-60,y-60))
        d.rounded_rectangle([x,y,x+w,y+h],18,fill=col+(255,))
        d.rounded_rectangle([x,y,x+w,y+h//2],18,fill=(255,255,255,40))
        return w
def render_scene(fn,i,t):
    sc=Scene(); sc.t=t; fn(sc,i,t); return sc.im
def caption_sprite(s,hi=None):
    k=('cap',s,hi)
    if k in _S: return _S[k]
    words=s.split(); lines=[]; cur=[]
    for i,w in enumerate(words):
        if len(' '.join(x for _,x in cur))+len(w)+1>28 and cur: lines.append(cur); cur=[(i,w)]
        else: cur.append((i,w))
    if cur: lines.append(cur)
    h=(len(lines)-1)*90+120
    im=Image.new('RGBA',(W-80,h+20),(0,0,0,0)); d=ImageDraw.Draw(im)
    f=font(50); kw=dict(direction='rtl',language='ar')
    d.rounded_rectangle([0,0,W-81,h],30,fill=(0,0,0,150))
    for j,l in enumerate(lines):
        txt=' '.join(x for _,x in l); tw=f.getlength(txt,**kw); right=(W-80)/2+tw/2; y=60+j*90
        if hi is not None:
            for idx,(wi,wd) in enumerate(l):
                if wi!=hi: continue
                pre=' '.join(x for _,x in l[:idx])+(' ' if idx else '')
                pw=f.getlength(pre,**kw) if pre else 0; ww=f.getlength(wd,**kw)
                x1=right-pw; x0=x1-ww
                d.rounded_rectangle([x0-12,y-38,x1+12,y+38],14,fill=ACC+(255,))
        for wi,wd in l:
            pass
        d.text(((W-80)/2,y),txt,font=f,fill=WH,anchor='mm',**kw)
        if hi is not None:
            for idx,(wi,wd) in enumerate(l):
                if wi!=hi: continue
                pre=' '.join(x for _,x in l[:idx])+(' ' if idx else '')
                pw=f.getlength(pre,**kw) if pre else 0; ww=f.getlength(wd,**kw)
                x1=right-pw; x0=x1-ww
                d.text(((x0+x1)/2,y),wd,font=f,fill=DKC,anchor='mm',**kw)
    _S[k]=im; return im
DKC=(10,18,38)
def dots(n,cur):
    k=('dots',n,cur)
    if k in _S: return _S[k]
    im=Image.new('RGBA',(n*52+10,50),(0,0,0,0)); d=ImageDraw.Draw(im)
    for i in range(n):
        x=30+i*52
        if i==cur: d.ellipse([x-20,5,x+20,45],fill=ACC+(255,))
        else: d.ellipse([x-16,9,x+16,41],outline=ACC+(160,),width=2,fill=(20,40,80,200))
        d.text((x,26),str(i+1),font=font(22),fill=DKC if i==cur else GR,anchor='mm')
    _S[k]=im; return im
def render(audio,caps,scenes,out,source):
    dur=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',audio]))
    tot=sum(len(c) for c in caps); t=0; bounds=[]
    for c in caps:
        l=dur*len(c)/tot; bounds.append((t,t+l)); t+=l
    o=subprocess.run(['ffmpeg','-i',audio,'-af','silencedetect=noise=-35dB:d=0.3','-f','null','-'],capture_output=True,text=True).stderr
    sil=[float(x)+0.15 for x in re.findall(r'silence_start: ([0-9.]+)',o)]
    nb=[]
    for k,(a,b) in enumerate(bounds):
        if k>0:
            c=min(sil,key=lambda x:abs(x-a)) if sil else a
            if abs(c-a)<=2.5: a=c
        nb.append([a,b])
    for k in range(len(nb)-1): nb[k][1]=nb[k+1][0]
    bounds=[tuple(x) for x in nb]
    import os,json
    if os.environ.get('BOUNDS'): bounds=[tuple(x) for x in json.loads(os.environ['BOUNDS'])]
    n=int(dur*FPS)+1
    json.dump([list(x) for x in bounds],open(out+'.bounds.json','w'))
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-']+([] if os.environ.get('FR0') else ['-i',audio])+['-c:v','libx264','-pix_fmt','yuv420p','-crf','17','-preset','medium',]+([] if os.environ.get('FR0') else ['-c:a','aac','-b:a','160k','-shortest'])+['-movflags','+faststart',out],stdin=subprocess.PIPE)
    brand=sprite_text('TECH PULSE LAB',40,ACC,True,False,True)
    srcs=sprite_text(source,28,GR,False,True)
    f0,f1=(int(os.environ['FR0']),min(n,int(os.environ['FR1']))) if os.environ.get('FR0') else (0,n)
    for f in range(f0,f1):
        tt=f/FPS
        idx=next((i for i,(a,b) in enumerate(bounds) if a<=tt<b),len(caps)-1)
        a,b=bounds[idx]; lt=tt-a
        im=make_bg(tt)
        # scene with slow push-in and transition
        layer=render_scene(scenes,idx,lt)
        if idx>0 and lt<0.3:
            pl=render_scene(scenes,idx-1,bounds[idx-1][1]-bounds[idx-1][0])
            e=lt/0.3; pa=pl.getchannel('A').point(lambda v:int(v*(1-e))); pl.putalpha(pa)
            layer=layer.transform((W,H),Image.AFFINE,(1,0,0,0,1,-int(e*0),),Image.BILINEAR) 
            im.alpha_composite(pl,(0,-int(e*80)))
        z=1.0+0.045*(lt/max(b-a,0.1))
        if z>1.001:
            lw,lh=int(W*z),int(H*z); lay=layer.resize((lw,lh),Image.BILINEAR)
            layer=lay.crop(((lw-W)//2,(lh-H)//2,(lw-W)//2+W,(lh-H)//2+H))
        im.alpha_composite(layer)
        # brand pulse
        im.alpha_composite(brand,(int(540-brand.width/2),int(110-brand.height/2)))
        dp=dots(len(caps),idx); im.alpha_composite(dp,(int(540-dp.width/2),160))
        # caption
        wl=[len(w)+1 for w in caps[idx].split()]; fr=lt/max(b-a,0.1)*0.97; acc=0; hi=0
        for q,x in enumerate(wl):
            acc+=x/sum(wl)
            if fr<acc: hi=q; break
        else: hi=len(wl)-1
        cs=caption_sprite(caps[idx],hi); e=ease(lt/0.3)
        cy=1560-(cs.height-140)//2+int((1-e)*50)
        if e<1:
            cs=cs.copy(); cs.putalpha(cs.getchannel('A').point(lambda v:int(v*e)))
        im.alpha_composite(cs,(40,cy-60))
        im.alpha_composite(srcs,(int(540-srcs.width/2),int(1800-srcs.height/2)))
        d=ImageDraw.Draw(im,'RGBA'); pw=int(W*tt/dur)
        d.rectangle([0,H-10,pw,H],fill=ACC+(255,)); d.ellipse([pw-12,H-17,pw+12,H+7],fill=(255,255,255,255))
        p.stdin.write(im.convert('RGB').tobytes())
    p.stdin.close(); p.wait()
    print(out,dur,[(round(a,1),round(b,1)) for a,b in bounds])
