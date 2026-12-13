"""Generate transparent silkscreens, not pre-lit render overlays."""
from pathlib import Path
import shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFont

root=Path(__file__).parent
(root/'checks').mkdir(exist_ok=True)
(root.parent/'frames').mkdir(exist_ok=True)
shutil.copyfile(root.parents[1]/'V4/src/PIA07782.jpg',root/'PIA07782.jpg')
rng=np.random.default_rng(17)
ink='#171f24'
red='#b43c1c'
white='#e0e0d6'
def start(w,h):
    global image,brush
    image=Image.new('RGBA',(w,h))
    brush=ImageDraw.Draw(image)
def typefit(text,x,y,w,h,c=ink,font='bahnschrift.ttf'):
    f=ImageFont.truetype('C:/Windows/Fonts/'+font,280)
    box=f.getbbox(text)
    mask=Image.new('L',(box[2]-box[0],box[3]-box[1]))
    ImageDraw.Draw(mask).text((-box[0],-box[1]),text,font=f,fill=255)
    image.paste(c,(x,y,x+w,y+h),mask.resize((w,h),Image.Resampling.LANCZOS))
def save(name):
    a=np.array(image)
    h,w=a.shape[:2]
    wear=np.array(Image.fromarray(rng.random((h//9,w//9)).astype('f')).resize((w,h)))
    a[:,:,3]=(a[:,:,3]*np.clip(.99-.105*wear+rng.normal(0,.026,(h,w)),0,1)).astype('uint8')
    a[:,:,3][wear+rng.random((h,w))>1.935]=0
    Image.fromarray(a).save(root/name)
start(2048,768)
typefit('01',36,22,850,714,ink,'impact.ttf')
for x in (261,645):brush.rectangle((x,0,x+13,766),fill=(0,0,0,0))
brush.rectangle((0,386,920,402),fill=(0,0,0,0))
brush.rectangle((1000,50,1028,721),fill=red)
brush.polygon([(1100,249),(1245,46),(1200,249)],fill=red)
brush.polygon([(1222,249),(1258,96),(1320,249)],fill=ink)
typefit('K-01',1390,71,542,168)
typefit('自然选择号',1104,317,845,162,ink,'msyhbd.ttc')
typefit('NATURAL SELECTION',1106,520,842,64)
typefit('DEEP SPACE  /  FLEET COMMAND     01',1106,664,834,37)
save('registry.png')
for name,text,tag in [('hatch','L2  承压舱','PRESSURIZED   /   DECK  02'),('drive','高危推进区','DANGER   //   DRIVE  06'),('port','03  工程坞','ORBITAL WORKS   /   BERTH 03')]:
    start(1024,256)
    brush.polygon([(15,205),(118,24),(221,205)],fill=red)
    typefit('!',105,92,25,88,white,'impact.ttf')
    typefit(text,265,27,726,122,ink,'msyhbd.ttc')
    typefit(tag,267,182,724,43)
    save(name+'.png')
start(1024,512)
typefit('K-01',34,21,948,365,ink,'impact.ttf')
typefit('N A T U R A L    S E L E C T I O N',43,417,937,58)
save('number.png')
