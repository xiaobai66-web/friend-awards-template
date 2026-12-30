from pathlib import Path
import json, sys
BASE=Path(__file__).resolve().parents[1]
sys.path.append(str(BASE))
LIB=BASE.parent
NAMES=["年度鸽王","年度恋爱脑","年度酒桌战神","年度熬夜王","年度赖床王","年度摸鱼大师"]
request=Path(sys.argv[1])
if str(request) in NAMES: request=LIB/request/'订单-v02.json'
FILE=request.resolve(strict=True)
order=json.loads(FILE.read_text('utf-8-sig'))
STYLE=NAMES.index(order['奖名'])
for name,limit in [('昵称',8),('典礼',8),('获奖感言',12),('头像',500)]:
    if not order[name].strip() or len(order[name])>limit: raise ValueError(f'{name} 需 1–{limit} 个字')
if len(order['聊天短句'])!=3 or any(not 1<=len(s.strip())<=10 for s in order['聊天短句']):raise ValueError('聊天短句需三条，每条1–10字')
order['lines']=['各位来宾，','下面揭晓','今晚的重量级奖项。','获得'+order['奖名']+'的是……']
DIR=Path(sys.argv[2]).resolve() if len(sys.argv)>2 else LIB/'work'/'v02'/order['奖名']