import config,sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import subprocess
from PIL import Image
if len(sys.argv)==2:
    def render(name):subprocess.run([sys.executable,'-X','utf8','-B',__file__,name,'子进程'],check=True)
    with ThreadPoolExecutor(3) as pool:list(pool.map(render,config.NAMES))
    m=Image.new('RGB',(1200,1470))
    for i,n in enumerate(config.NAMES):m.paste(Image.open(config.LIB/'work/v02'/(n+'近景.jpg')),(0,i*245))
    m.save(config.LIB/'work/v02/六款近景.jpg',quality=96)
else:
    import banquet as b,encore as e
    m=Image.new('RGB',(1200,245));ns=[[13,28,37,53],[9,25,36,52],[17,27,29,56],[9,23,36,52],[6,35,37,54],[9,24,41,54]][b.STYLE]
    for i,n in enumerate(ns):
        if i<3:m.paste(b.frame(52+n).crop((0,288,720,876)).resize((300,245)),(300*i,0))
        else:m.paste(e.sticker(n/76).crop((0,132,720,720)).resize((300,245)),(300*i,0))
    m.save(config.LIB/'work/v02'/(config.order['奖名']+'近景.jpg'),quality=96)