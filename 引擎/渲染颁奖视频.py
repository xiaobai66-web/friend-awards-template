"""python -X utf8 -B 开拍-v02.py 年度鸽王 v02  或  python -X utf8 -B 开拍-v02.py 全部 v02"""
import sys, subprocess,re, json
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
base=Path(__file__).resolve().parent.parent
names=["年度鸽王","年度恋爱脑","年度酒桌战神","年度熬夜王","年度赖床王","年度摸鱼大师"]
def shoot(item):
    f=(base/item/'订单-v02.json') if item in names else Path(item).resolve(strict=True)
    name=json.loads(f.read_text('utf-8-sig'))['奖名']
    if name not in names:raise ValueError(name)
    dest=base/name/version
    for script in ('main.py','复核.py'):
        subprocess.run([sys.executable,'-B','-X','utf8',base/'共用'/'v02'/script,f,dest],check=True)
if __name__=='__main__':
    item,version=sys.argv[1:]
    if not re.fullmatch(r'[A-Za-z0-9一-龥_-]{1,45}',version):raise ValueError('请指定不含路径符号的新版本号')
    with ThreadPoolExecutor(3) as workers:list(workers.map(shoot,names if item=='全部' else [item]))
