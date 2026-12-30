import stage,sys
from PIL import Image
Image.fromarray(stage.wide(.67)).crop((56,345,664,925)).resize((360,344)).save(sys.argv[2])