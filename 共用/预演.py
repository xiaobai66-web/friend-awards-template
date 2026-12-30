import sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import subprocess
names=["年度鸽王","年度恋爱脑","年度酒桌战神","年度熬夜王","年度赖床王","年度摸鱼大师"]
if len(sys.argv)==1:
    def render(name):subprocess.run([sys.executable,'-X','utf8','-B',__file__,name],check=True)
    with ThreadPoolExecutor(3) as pool:list(pool.map(render,names))
else:
    import banquet as b,encore as e
    from PIL import Image
    m=Image.new('RGB',(1200,668))
    for i,n in enumerate([0,15,23,29,41,56]):
        m.paste(b.frame(52+n).resize((200,356)),(200*i,0))
    for i,n in enumerate([0,12,18,24,34,49]):m.paste(e.sticker(n/60).resize((200,200)),(i*200,356))
    for i,n in enumerate([5,18,24,30,37,44,51,59,64,70]):m.paste(Image.fromarray(e.finale(n)).crop((0,160,720,832)).resize((120,112)),(i*120,556))
    m.save(b.DIR.with_suffix('.jpg'),quality=96)