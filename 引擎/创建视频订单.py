"""Copy a template and record a new portrait's three anchor points without touching the original."""
import json,sys,re,os
from pathlib import Path
from PIL import Image,ImageOps
base=Path(__file__).resolve().parent.parent
labels=['左眼','右眼','唇中']
def pick(im):
    import tkinter as tk
    from PIL import ImageTk
    win=tk.Tk();points=[]
    scale=min((win.winfo_screenwidth()*.77)/im.width,(win.winfo_screenheight()*.72)/im.height,2.)
    small=im.resize((round(im.width*scale),round(im.height*scale)),Image.Resampling.LANCZOS)
    photo=ImageTk.PhotoImage(small);win.title('按画面方向点三下 · 右键重来')
    tip=tk.Label(win,font=('Microsoft YaHei UI',14));tip.pack(pady=8)
    pad=tk.Canvas(win,width=small.width,height=small.height,background='#444452',highlightthickness=0);pad.pack()
    pad.create_image(0,0,image=photo,anchor='nw')
    def show():
        tip.configure(text=('点画面左侧瞳孔','点画面右侧瞳孔','点上下唇交界的中点','回车保存新订单 · 右键重来')[len(points)])
    def tap(e):
        if len(points)<3:
            points.append([round(e.x/scale),round(e.y/scale)])
            pad.create_oval(e.x-4,e.y-4,e.x+4,e.y+4,fill='cyan',outline='black',tags='mark');show()
    def reset(e):points.clear();pad.delete('mark');show()
    def cancel():points.clear();win.destroy()
    def save(e):
        if len(points)==3:win.destroy()
    pad.bind('<Button-1>',tap);pad.bind('<Button-3>',reset);win.bind('<Return>',save);win.protocol('WM_DELETE_WINDOW',cancel);show();win.mainloop()
    if len(points)!=3:raise SystemExit('已取消')
    return points

def create(template,tag,avatar,nick,quote,points=None):
    if not re.fullmatch(r'[A-Za-z0-9一-龥_-]{1,45}',tag):raise ValueError('订单号请用中文、英数、下划线或短横线')
    if not 0<len(nick)<=8 or not 0<len(quote)<=12:raise ValueError('昵称 1–8 字，感言 1–12 字')
    f=base/template/'订单-v02.json';order=json.loads(f.read_text('utf-8-sig'))
    dest=base/'接单'/tag
    if dest.exists():raise FileExistsError(dest)
    im=ImageOps.exif_transpose(Image.open(avatar)).convert('RGBA')
    if im.getchannel('A').getextrema()[0]==255:raise ValueError('请用透明底头像')
    points=points or pick(im)
    order['校准']=dict(zip(labels,points),缩放=1,横移=0,纵移=0,旋转=0)
    order.update(头像=os.path.relpath(Path(avatar).resolve(),dest),昵称=nick,获奖感言=quote,颁奖录音=os.path.relpath((f.parent/order['颁奖录音']).resolve(),dest))
    if len(quote)<=10:order['聊天短句'][1 if template=='年度鸽王' else 2]=quote
    if '回复' in order:order['回复']=quote
    if '消息' in order:order['消息']=quote
    dest.mkdir(parents=True,exist_ok=False)
    (dest/'订单.json').write_text(json.dumps(order,ensure_ascii=False,indent=2),encoding='utf8')
    print('请核对聊天短句和专属道具文字：',dest/'订单.json')
    print(f'python -X utf8 -B 一键生成颁奖视频.ps1 -奖项 {template} -订单号 {tag} -头像 <头像路径> -昵称 {nick} -感言 {quote}')
if __name__=='__main__':create(*sys.argv[1:])
