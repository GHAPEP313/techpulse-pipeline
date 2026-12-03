from eng import *
# Original isometric toolkit for Tech Pulse Lab (code-drawn, no third-party assets)
K=64  # half tile width
def proj(ox,oy,x,y,z=0): return (ox+(x-y)*K, oy+(x+y)*K/2-z)
def shade(c,f): return tuple(max(0,min(255,int(v*f))) for v in c)
def slab(im,ox,oy,n=4,col=(34,58,104),edge=ACC,al=255):
    d=ImageDraw.Draw(im,'RGBA'); a=n
    pts=[proj(ox,oy,0,0),proj(ox,oy,a,0),proj(ox,oy,a,a),proj(ox,oy,0,a)]
    th=34
    d.polygon([pts[3],pts[2],(pts[2][0],pts[2][1]+th),(pts[3][0],pts[3][1]+th)],fill=shade(col,0.55)+(al,))
    d.polygon([pts[2],pts[1],(pts[1][0],pts[1][1]+th),(pts[2][0],pts[2][1]+th)],fill=shade(col,0.4)+(al,))
    d.polygon(pts,fill=col+(al,),outline=edge+(160,))
    for k in range(1,a):
        d.line([proj(ox,oy,k,0),proj(ox,oy,k,a)],fill=edge+(40,)); d.line([proj(ox,oy,0,k),proj(ox,oy,a,k)],fill=edge+(40,))
def box(im,ox,oy,x,y,w,dp,h,col=(90,130,200),z0=0,al=255,edge=None):
    d=ImageDraw.Draw(im,'RGBA'); z1=z0+h
    A=proj(ox,oy,x,y,z1);B=proj(ox,oy,x+w,y,z1);C=proj(ox,oy,x+w,y+dp,z1);D=proj(ox,oy,x,y+dp,z1)
    B0=proj(ox,oy,x+w,y,z0);C0=proj(ox,oy,x+w,y+dp,z0);D0=proj(ox,oy,x,y+dp,z0)
    d.polygon([D,C,C0,D0],fill=shade(col,0.62)+(al,),outline=(0,0,0,60))
    d.polygon([C,B,B0,C0],fill=shade(col,0.42)+(al,),outline=(0,0,0,60))
    d.polygon([A,B,C,D],fill=shade(col,1.15)+(al,),outline=(edge or WH)+(110,))
def server(im,ox,oy,x,y,col=(90,130,200),al=255,lit=True,led=GN):
    box(im,ox,oy,x,y,0.7,0.7,1.9*K*0.5,col,0,al)
    d=ImageDraw.Draw(im,'RGBA')
    for k in range(3):
        p=proj(ox,oy,x+0.7,y+0.05,12+k*22); q=proj(ox,oy,x+0.7,y+0.62,12+k*22)
        d.line([p,q],fill=(255,255,255,int(al*0.35)),width=4)
    if lit:
        p=proj(ox,oy,x+0.7,y+0.12,66); d.ellipse([p[0]-5,p[1]-5,p[0]+5,p[1]+5],fill=led+(al,))
def doc(im,cx,cy,w=70,h=90,col=WH,al=255,rot=0,line=(150,165,190)):
    s=Image.new('RGBA',(w+20,h+20),(0,0,0,0)); d=ImageDraw.Draw(s)
    d.rounded_rectangle([10,10,10+w,10+h],8,fill=col+(al,))
    for k in range(4): d.line([(22,26+k*16),(w-2,26+k*16)],fill=line+(al,),width=5)
    s=s.rotate(rot,expand=True,resample=Image.BICUBIC); im.alpha_composite(s,(int(cx-s.width/2),int(cy-s.height/2)))
def badge(s,n,x,y,dl=0,col=ACC):
    sp=Image.new('RGBA',(150,130),(0,0,0,0)); d=ImageDraw.Draw(sp)
    pts=[(75+60*math.cos(math.radians(a)),65+60*math.sin(math.radians(a))) for a in range(30,390,60)]
    d.polygon(pts,fill=col+(255,),outline=WH+(255,)); d.text((75,65),f'{n:02d}',font=font(54),fill=DK,anchor='mm')
    s.put(sp,x,y,dl,'pop')
DK=(10,18,38)
def pill(s,txt,x,y,dl=0,col=WH,fg=DK,sz=50):
    t=sprite_text(txt,sz,fg,True,False)
    sp=Image.new('RGBA',(t.width+40,t.height+16),(0,0,0,0)); ImageDraw.Draw(sp).rounded_rectangle([0,0,sp.width-1,sp.height-1],sp.height//2,fill=col+(255,))
    sp.alpha_composite(t,(20,8)); s.put(sp,x,y,dl,'slide')
def quote_card(s,x0,y0,w,text,hl,domain,dl=0.2,sz=36):
    """white source card: text with highlighted phrase, domain footer"""
    ft=font(sz,False); lines=[]; cur=''
    for wd in text.split():
        if ft.getlength(cur+' '+wd)>w-70 and cur: lines.append(cur); cur=wd
        else: cur=(cur+' '+wd).strip()
    lines.append(cur); h=len(lines)*(sz+14)+120
    im=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle([0,0,w-1,h-1],26,fill=(245,247,250,255))
    y=28
    for l in lines:
        x=35
        for wd in l.split():
            tw=ft.getlength(wd+' ')
            if wd.strip('.,"“”') and any(wd.strip('.,"“”').lower()==h_.lower() for h_ in hl.split()):
                d.rectangle([x-2,y+2,x+tw-6,y+sz+6],fill=(255,200,80,255))
            d.text((x,y),wd,font=ft,fill=(30,35,50,255)); x+=tw
        y+=sz+14
    d.text((35,h-62),domain,font=font(30,True),fill=(0,110,160,255)); 
    sp=Image.new('RGBA',(w+60,h+60),(0,0,0,0)); sh=Image.new('RGBA',sp.size,(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle([30,40,30+w,40+h],26,fill=(0,0,0,150))
    sp.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16))); sp.alpha_composite(im,(30,30))
    s.put(sp,x0+w/2,y0+h/2,dl,'slide')
    return h
