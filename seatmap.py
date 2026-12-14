"""Make seat-map plates. usage: python3 seatmap.py <seatmap.png> <key> x0 y0 x1 y1 height cx [top]
Crops the Delta seat map, places it on a dark navy 2304x1296 plate -> img/<key>.jpg.
Wide crops (First/Comfort): height 560-640, cx 1500, top 140-150. Tall crops (full / Main): height 980, cx 1700, no top."""
import sys
from PIL import Image, ImageDraw
src,key,x0,y0,x1,y1,h,cx=sys.argv[1],sys.argv[2],*map(int,sys.argv[3:9]); top=int(sys.argv[9]) if len(sys.argv)>9 else None
c=Image.open(src).convert("RGBA").crop((x0,y0,x1,y1)); c=c.resize((round(c.width*h/c.height),h),Image.LANCZOS)
bg=Image.new("RGB",(2304,1296)); d=ImageDraw.Draw(bg)
for y in range(1296):
    t=y/1296; d.line([(0,y),(2304,y)],fill=(int(10+8*t),int(22+14*t),int(48+22*t)))
bg.paste(c,(cx-c.width//2,(1296-h)//2 if top is None else top),c); bg.save(f"img/{key}.jpg",quality=95)
