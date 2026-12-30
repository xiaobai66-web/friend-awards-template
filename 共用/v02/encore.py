"""Shared award-card / sticker acting rig. 3.6 seconds, no raw photo reveal."""
import numpy as np, cv2,random
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from math import sin,cos,pi
from functools import lru_cache
import banquet as b
from banquet import DIR,order,ease,key
from stage import star
from acting import rig
from config import LIB
ORIG=LIB/'素材'
GIF=DIR/'聊天.gif'
L=Image.Resampling.LANCZOS
def at(im,p,x,y,w=None,angle=0):
    if w is not None:p=p.resize((round(w),round(w*p.height/p.width)),L)
    if angle:p=p.rotate(angle,expand=True,resample=Image.Resampling.BICUBIC)
    im.paste(p,(round(x-p.width/2),round(y-p.height/2)),p)
@lru_cache(None)
def stage():
    # Build the stage from only the empty wings and pedestal of the old ceremony.
    src=Image.open(ORIG/'gold.png').convert('RGB').resize((720,1280),L)
    y,x=np.mgrid[:1280,:720].astype(np.float32)
    m=np.exp(-((x-361)/337)**2-((y-645)/395)**2)
    gloss=m*(.88+.12*np.cos(x*.046))
    rgb=np.stack((21+92*gloss,4+40*gloss,6+10*gloss),axis=2)
    mask=np.maximum(1-np.clip((np.minimum(x,719-x)-58)/56,0,1),np.clip((221-y)/37,0,1))
    mask*=np.clip((756-y)/101,0,1)
    canvas=np.asarray(src)*mask[:,:,None]+rgb*(1-mask[:,:,None])
    floor=np.clip((y-967)/34,0,1)[:,:,None]
    return Image.fromarray(np.uint8(canvas*(1-floor)+np.asarray(src)*floor))
@lru_cache(None)
def smallstage():
    im=stage().resize((720,939),L).crop((0,0,720,720))
    return im
@lru_cache(None)
def label(msg,size,style):
    ft=ImageFont.truetype('C:/Windows/Fonts/'+('NotoSerifSC-VF.ttf' if style=='gold' else 'NotoSansSC-VF.ttf'),size)
    ft.set_variation_by_axes([900])
    mask=Image.new('L',(size*(len(msg)+2),size*2))
    d=ImageDraw.Draw(mask)
    d.text((size*.5,size),msg,fill=255,font=ft,anchor='lm')
    mask=mask.crop(mask.getbbox());w,h=mask.size
    c=Image.new('RGBA',(w+48,h+48))
    if style=='gold':
        stops=np.array([[255,227,143],[255,254,221],[255,222,149],[211,133,49],[255,235,168],[255,212,129]])
        v=np.stack([np.interp(np.linspace(0,1,h),[0,.2,.46,.52,.81,1],p) for p in stops.T],axis=1)
        ink=Image.fromarray(np.uint8(np.repeat(v[:,None,:],w,axis=1)))
    else:ink=Image.new('RGB',(w,h),'#fff5ce')
    thick=9 if style=='chat' else 3
    m=Image.new('L',c.size);m.paste(mask,(24,24))
    strokes=Image.fromarray(cv2.dilate(np.array(m),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*thick+1,2*thick+1))))
    c.paste((38,4,5,255),(0,5,*[c.width,c.height+5]),strokes)
    c.paste((68,15,7,255),(0,0,*c.size),strokes)
    c.paste(ink,(24,24),mask)
    return c
def write(im,msg,y,size,style,limit,zoom=1.):
    p=label(msg,size,style)
    at(im,p,360,y,max(2,min(limit,p.width)*zoom))
def sticker(t):
    p=t%1
    im=smallstage().copy();d=ImageDraw.Draw(im)
    for w,c in [(9,'#923a0c'),(4,'#ffcc65'),(2,'#fff4c6')]:
        d.ellipse((32,28,688,119),outline=c,width=w)
    for i in range(10):
        a=i*pi/5+2*pi*p
        star(d,360+327*cos(a),74+46*sin(a),8+4*sin(a*2),'#fff1a4')
    a=rig(p,True);im.paste(a,mask=a)
    first,second,reset=[(.27,.61,.944),(.23,.52,.94),(.255,.57,.936),(.24,.5,.925),(.415,.616,.929),(.228,.439,.945)][b.STYLE]
    i=0 if p<first or p>=reset else (1 if p<second else 2)
    write(im,order['聊天短句'][i],71,104,'chat',630,1+.018*sin(p*2*pi))
    return im
def make_gif():
    if GIF.exists():raise FileExistsError(GIF)
    frames=[sticker(i/60).resize((240,240),L) for i in range(60)]
    sheet=Image.new('RGB',(120,120*60))
    for i,a in enumerate(frames):sheet.paste(a.resize((120,120)),(0,120*i))
    pal=sheet.quantize(224,dither=Image.Dither.NONE)
    seq=[im.quantize(palette=pal,dither=Image.Dither.NONE) for im in frames]
    seq[0].save(GIF,save_all=True,append_images=seq[1:],duration=60,loop=0,disposal=1,optimize=False)
def finale(n):
    # Hold on the award-specific reaction for the final beat.
    t=n/24
    p=t/3.48
    im=stage().copy()
    a=rig(p)
    # Fade only the lower edge of the jacket.
    mask=np.uint8(np.clip((720-np.arange(720))/65,0,1)*255)
    m=np.array(a);m[:,:,3]=np.uint8(m[:,:,3]*mask[:,None].astype(float)/255)
    at(im,Image.fromarray(m),360,526,round(720+92*(1-ease(t,0,.32))))
    d=ImageDraw.Draw(im)
    r=random.Random(190)
    for j in range(72):
        u=r.uniform(10,710)+18*sin(4*t+j)
        v=(r.uniform(0,1270)+t*r.uniform(102,280))%1280
        if (142<u<573 and 118<v<1090) or v<199:continue
        c=r.choice(['#ffe091','#e99423','#ffefc3','#b72619'])
        d.line((u,v,u+11*sin(j+t*4),v+12*cos(j+t*3)),fill=c,width=4)
    for xx,yy,k in [(529,323,.3),(145,384,.55),(620,578,.2),(79,591,.7)]:
        star(d,xx,yy,19*(.51+.48*cos(7*(t-k)))+1,'#ffedb3')
    write(im,order['奖名'],149,84,'gold',615)
    write(im,order['昵称'],929,94,'gold',527)
    if n>=4:
        z=key(t,(.125,.1),(.26,1.06),(.35,1))
        write(im,'“'+order['获奖感言']+'”',1051,73,'cream',634,z)
    if n<5:im=Image.blend(im,Image.new('RGB',im.size,'#fff0d3'),.65*(1-n/5)**2)
    return np.asarray(im)