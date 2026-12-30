import config,track
from pathlib import Path
import soundfile as sf,numpy as np
track.DIR.mkdir(exist_ok=True,parents=True)
track.mux(config.LIB/config.order['奖名']/'v01/颁奖.mp4',track.DIR/'声音试样.mp4')
x,r=sf.read(track.DIR/'master.wav');s,r=sf.read(config.FILE.parent/config.order['颁奖录音']);print(track.CUT,track.TOTAL,np.corrcoef(x[8000:8000+len(s),0],s[:,0])[0,1], np.abs(x).max())