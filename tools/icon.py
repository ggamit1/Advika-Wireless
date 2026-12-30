from PIL import Image,ImageDraw,ImageFilter
from pathlib import Path
import math
S=512
im=Image.new('RGBA',(S,S)); pixels=im.load()
for y in range(S):
 for x in range(S):
  a=max(0,1-math.hypot(x-115,y-92)/450)
  b=max(0,1-math.hypot(x-435,y-390)/390)
  pixels[x,y]=(int(15+25*a+54*b),int(17+67*a+25*b),int(42+87*a+119*b),255)
mask=Image.new('L',im.size);ImageDraw.Draw(mask).rounded_rectangle((8,8,504,504),radius=120,fill=255);im.putalpha(mask)
shadow=Image.new('RGBA',im.size);d=ImageDraw.Draw(shadow);d.rounded_rectangle((163,94,357,446),radius=78,fill=(0,0,0,160));im.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(22)))
d=ImageDraw.Draw(im);d.rounded_rectangle((151,65,361,421),radius=81,fill=(156,227,230,95),outline=(211,255,249,230),width=4)
d.rounded_rectangle((161,75,351,411),radius=72,fill=(28,66,86,255))
d.ellipse((182,105,218,141),fill=(120,249,210,255))
d.ellipse((184,164,328,308),fill=(15,37,56,255),outline=(200,190,255,255),width=5)
d.ellipse((225,205,287,267),fill=(201,188,255,255))
for x,y in [(256,182),(304,236),(256,290),(208,236)]:
 d.ellipse((x-6,y-6,x+6,y+6),fill=(200,252,244,255))
d.rounded_rectangle((186,335,244,374),radius=19,fill=(79,138,160,255))
d.rounded_rectangle((268,335,326,374),radius=19,fill=(79,138,160,255))
d.line((200,354,230,354),fill=(218,255,251),width=4)
d.line((282,354,312,354),fill=(218,255,251),width=4)
d.line((297,339,297,369),fill=(218,255,251),width=4)
d.rounded_rectangle((353,351,478,476),radius=37,fill=(27,29,67,255),outline=(200,190,255,255),width=3)
d.line([(386,382),(444,445),(414,464),(414,362),(444,382),(386,445)],fill=(215,203,255,255),width=8,joint='curve')
out=Path('app/src/main/res/drawable-nodpi/ic_launcher.png');out.parent.mkdir(parents=True,exist_ok=True);im.resize((192,192),Image.Resampling.LANCZOS).save(out)
