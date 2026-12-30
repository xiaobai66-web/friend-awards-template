"""Reverse shot: high jib over the stalls. Audience plates contain no portrait."""
from stage import np,Image,ImageDraw,cv2,random,cos,sin,pi,lru_cache,blur,bloom,glow,key,ease,dust,x,y
@lru_cache(None)
def auditorium():
    k=3
    r=random.Random(311)
    im=Image.new('RGB',(720*k,1280*k),'#240e1f')
    d=ImageDraw.Draw(im)
    def oval(u,v,a,b,col):
        d.ellipse(((u-a)*k,(v-b)*k,(u+a)*k,(v+b)*k),fill=col)
    def poly(pts,col):
        d.polygon([(u*k,v*k) for u,v in pts],fill=col)
    def stroke(pts,c,w):
        d.line([(u*k,v*k) for u,v in pts],fill=c,width=max(1,round(w*k)))
    def guest(u,v,w):
        skin=r.choice(['#d79a69','#f0ba8a','#bf8262','#f4c795','#b57150','#d49165'])
        dark=r.choice(['#201322','#3b1c1e','#28171a','#0c0b16','#130d15','#472b28','#8c5638'])
        tux=r.random()<.55
        sc=r.choice(['#292336','#171525','#1e1a29','#202635']) if tux else r.choice(['#214849','#772540','#323456','#342238','#923028','#c39955','#28435c'])
        def dot(i,j,a,b,col):oval(u+i*w,v+j*w,a*w,b*w,col)
        def shape(l,c):poly([(u+a*w,v+b*w) for a,b in l],c)
        dot(0,.47,.49,.48,'#bd663b')
        dot(0,.48,.476,.47,'#6c1830')
        dot(0,.51,.43,.45,'#421324')
        dot(0,.50,.407,.344,sc)
        shape([(-.39,.53),(.39,.53),(.34,.97),(-.34,.97)],sc)
        off=r.uniform(-.035,.035)
        dot(0,.16,.115,.152,skin)
        if tux:
            shape([(-.185,.18),(.19,.18),(0,.653)],'#fff0dc')
            for s in [-1,1]:
                shape([(0,.26),(.12*s,.217),(.124*s,.32)],'#1b101d')
                shape([(.19*s,.16),(.29*s,.3),(.223*s,.31),(0,.659)],'#454053')
            dot(0,.405,.019,.021,'#1b101d')
        else:
            dot(0,.19,.226,.115,skin)
            if r.random()<.66:
                for j in range(8):dot(.166*cos(j*.45),.203+.09*sin(j*.45),.022,.022,'#ffeebe')
            if r.random()<.55:dot(off,-.284,.132,.123,dark)
            else:dot(off,-.013,.263,.311,dark)
        dot(off,-.117,.219,.221,dark)
        dot(off,.016,.198,.072,skin)
        dot(off,-.02,.174,.195,skin)
        dot(off-.03,-.183,.181,.084,dark)
        dot(off+.038,-.213,.153,.067,dark)
        dot(off-.06,-.276,.071,.016,'#966546')
        eye=off+.044*(360-u)/360
        glass=tux and r.random()<.24
        for side in [-1,1]:
            if glass:
                dot(eye+.073*side,-.02,.064,.064,'#241722')
                dot(eye+.073*side,-.02,.047,.047,'#dda879')
            dot(eye+.073*side,-.02,.022,.029,'#23151e')
            if not tux:dot(off+.193*side,.094,.022,.028,'#ffde9a')
        dot(eye,.085,.046,.014,'#7c3229')
    # Three curved balcony tiers with illuminated rails and gold sconces
    for u in range(0,720,3):
        shade=round(18+10*cos(.112*u))
        stroke([(u,0),(u,416)],(48+shade,13,26),3)
    arch=lambda u: ((u-360)/360)**2
    for v0 in (45,162,277):
        for u in range(10,736,62):
            v=v0-48-48*arch(u)
            stroke([(u,v-23),(u,v+11)],'#c97736',5)
            oval(u,v+5,5,11,'#fff3b7')
        for row in range(2):
            for j in range(35):
                u=22*j-8+row*10
                guest(u,v0+row*21-48*arch(u)+r.uniform(-3,3),21)
        for off,w,col in [(52,43,'#411320'),(35,7,'#aa582c'),(33,2,'#ffc176'),(69,7,'#a06033'),(71,2,'#ffe1a1')]:
            stroke([(u,v0+off-48*arch(u)) for u in range(0,725,4)],col,w)
        for u in range(0,727,14):
            oval(u,v0+51-48*arch(u),1.95,1.95,'#ffdc89')
    # Central carpet and aisle footlights. Row pitch widens toward camera.
    poly([(337,347),(383,347),(451,1280),(269,1280)],'#8c1524')
    for s in [-1,1]:
        for h,c in [(0,'#ab5c30'),(4,'#ffc069'),(7,'#f4aa4d')]:
            stroke([(360+s*(22+h),347),(360+s*(91+h),1280)],c,1.1)
    v=370
    for row in range(19):
        w=26+row*2.73
        for side in [-1,1]:
            half=27+(v-347)*.074
            oval(360+side*(half-6),v+9,2+row*.09,1.8,'#ffdb89')
            for j in range(16):
                u=360+side*(half+(j+.49+.24*(row%2))*w)
                if u<-w or u>720+w:break
                guest(u+r.uniform(-.05,.05)*w,v-47*arch(u)+r.uniform(-.075,.075)*w,w*.99)
        v+=w*.954
    return np.asarray(im.resize((720,1280),Image.Resampling.LANCZOS),np.float32)

def reverse(p):
    base=auditorium()
    u=key(p,(0,53),(.32,651),(.64,117),(.89,616),(1,485))
    v=key(p,(0,333),(.31,516),(.67,645),(1,750))
    brightness=.53+.12*np.exp(-((y-466)/306)**2)
    haze=0
    for sx,ex,ey,rad,gain in [(660,u,v,108+43*p,.85),(29,682-u*.89,344+.27*v,96,.46*(1-ease(p,.70,.99)))]:
        d2=((x-ex)/(rad*1.13))**2+((y-ey)/(rad*.76))**2
        frac=(y+155)/(ey+155)
        ray=np.abs(x-(sx+(ex-sx)*frac))/(frac*rad*1.12)
        brightness+=gain*(.48*np.clip((1.19-d2)*2.18,0,1)+.14*np.exp(-d2*.63))
        haze=haze+gain*(np.clip((1.05-ray)*6,0,1)*(.55+.45*np.clip(1-ray,0,1))*np.clip((ey+27-y)/92,0,1))
    rgb=base*brightness[:,:,None]+haze[:,:,None]*np.float32([76,64,45])
    rgb+=np.float32([3,2,10])
    rgb*=np.clip(1-.19*((x-360)/360)**2-.28*((y-612)/686)**2,.43,1)[:,:,None]
    out=np.uint8(np.clip(rgb,0,255))
    # Pull focus into the stalls as the operator swings across the house.
    for tier,rad in [(255,1.2),(362,.68)]:
        out[:tier]=blur(out[:tier],rad)
    for j in range(11):
        u0=30+j*66
        for v0 in [96,213,328]:
            glow(out,u0,v0-48*((u0-360)/360)**2,9,.45+.15*sin(j+p*5))
    for j in range(11):
        sx=(61+j*87+17*j*j)%700+10;sy=274+(j*197)%659
        flash=max(0,1-abs(p-((j*.171+.05)%1))*32)
        if flash:glow(out,sx,sy,20+15*flash,flash*1.85)
    z=1.026+.25*p+.32*p*p
    mat=cv2.getRotationMatrix2D((360,755),0,z)
    mat[:,2]+=[16*sin(2*pi*p)*p-186*ease(p,.57,1),-99*p*p]
    out=cv2.warpAffine(out,mat,(720,1280),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    return bloom(out)

