"""Generic isometric Short template: builds scene functions from a job's script.json."""
import math
from iso import *
OX,OY=540,640
ORD=['الأول','الثاني','الثالث','الرابع','الخامس','السادس']
def make(job):
    lines=job['lines']; n=len(lines)
    def scene(s,i,t):
        ln=lines[i]; im=s.im; kind=ln.get('kind','point')
        if kind=='hook':
            slab(im,OX,OY,5); box(im,OX,OY,2,2,1,1,70,(120,130,160),0,255)
            s.T(ln.get('kicker',job['title']),64,ACC,540,200,0,'fade')
            if ln.get('big'): s.L(ln['big'],70,GR,OX+10,OY+330,0.3,'pop',glow=True)
        elif kind=='outro':
            s.L('TECH PULSE LAB',84,ACC,540,520,0.1,'zoom',glow=True,flt=6); s.T('تابعنا',100,WH,540,680,0.5,'pop')
            for k in range(min(6,n)):
                x=150+(k%3)*300; y=900+(k//3)*180; s.card(x,y,x+260,y+140,CARD,0.8+k*0.15,ACC,'pop'); s.L(f'{k+1:02d}',60,ACC,x+130,y+70,0.9+k*0.15,'fade')
        else:
            num=ln.get('num',i)
            badge(s,num,170,330,0); s.T(ORD[(num-1)%6],54,WH,330,330,0.1,'fade')
            if ln.get('tag'): pill(s,ln['tag'],540,420,0.2)
            slab(im,OX,OY+40,5); box(im,OX,OY+40,2,2,1,1,80+20*math.sin(t*2),(120,130,160),0,255)
            if ln.get('big'): s.L(ln['big'],150,ln.get('color_hex') and ACC or ACC,540,1180,0.2,'zoom',glow=True)
            if ln.get('sub'): s.T(ln['sub'],58,WH,540,1310,0.4,'slide')
            if ln.get('quote'): quote_card(s,110,820,860,ln['quote'],ln.get('quote_hl',''),ln.get('domain',''),0.4,34)
    return scene
