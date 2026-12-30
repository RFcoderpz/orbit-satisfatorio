import numpy as np, subprocess, math, random
from PIL import Image, ImageDraw, ImageFont

W,H=720,1280; FPS=30; DUR=24; N=FPS*DUR
CX,CY=360,660; R0=300
random.seed(7); np.random.seed(7)
font_big=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',92)
font_sm=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',40)
COLORS=[(255,255,255),(255,80,90),(255,180,60),(255,230,90),(90,220,130),(80,190,255),(170,120,255),(255,120,200)]

balls=[]  # x,y,vx,vy,r,color
def spawn(x,y):
    a=random.uniform(0,2*math.pi); s=random.uniform(120,320)
    balls.append([x,y,math.cos(a)*s,math.sin(a)*s,random.uniform(9,15),random.choice(COLORS)])
spawn(CX,CY-180)

proc=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','18','-pix_fmt','yuv420p','/home/hatch/workspace/imagine_media/orbit-satisfatorio.mp4'],stdin=subprocess.PIPE)

explode_t=21.0
next_spawn=2.0
for f in range(N):
    t=f/FPS; dt=1/FPS
    # ring radius: press slowly shrinks then explodes open
    if t<explode_t:
        R=R0-55*(t/explode_t)
    else:
        R=R0-55+900*(t-explode_t)
    # spawn doubling
    if t>=next_spawn and t<explode_t:
        cur=len(balls)
        for _ in range(min(cur,900-cur)):
            b=random.choice(balls); spawn(b[0]+random.uniform(-8,8),b[1]+random.uniform(-8,8))
        next_spawn+=2.1
    # physics substeps
    for _ in range(2):
        sdt=dt/2
        for b in balls:
            b[3]+=520*sdt  # gravity
            b[0]+=b[2]*sdt; b[1]+=b[3]*sdt
            dx,dy=b[0]-CX,b[1]-CY; d=math.hypot(dx,dy) or 1
            if t<explode_t and d>R-b[4]:
                nx,ny=dx/d,dy/d
                b[0]=CX+nx*(R-b[4]); b[1]=CY+ny*(R-b[4])
                vn=b[2]*nx+b[3]*ny
                if vn>0:
                    b[2]-=1.92*vn*nx; b[3]-=1.92*vn*ny
                    # tangential boost for orbit feel
                    b[2]+=-ny*26; b[3]+=nx*26
            if t>=explode_t and f%1==0:
                pass
    if abs(t-explode_t)<dt/2:
        for b in balls:
            dx,dy=b[0]-CX,b[1]-CY; d=math.hypot(dx,dy) or 1
            b[2]+=dx/d*random.uniform(250,650); b[3]+=dy/d*random.uniform(250,650)-180
    img=Image.new('RGB',(W,H),(12,12,20)); dr=ImageDraw.Draw(img)
    # press ring
    if t<explode_t+0.4:
        dr.ellipse([CX-R-14,CY-R-14,CX+R+14,CY+R+14],outline=(210,215,230),width=16)
        dr.ellipse([CX-R-30,CY-R-30,CX+R+30,CY+R+30],outline=(70,75,95),width=6)
    for b in balls:
        x,y,r=b[0],b[1],b[4]
        dr.ellipse([x-r,y-r,x+r,y+r],fill=b[5])
        dr.ellipse([x-r*0.45,y-r*0.55,x-r*0.05,y-r*0.15],fill=(255,255,255))
    label='BOOM!' if t>=explode_t else str(len(balls))
    tw=dr.textlength(label,font=font_big)
    dr.text(((W-tw)/2,120),label,font=font_big,fill=(255,255,255))
    sub='uma bolinha entra...' if t<2 else ('a prensa faz o resto' if t<explode_t else '')
    if sub:
        tw=dr.textlength(sub,font=font_sm)
        dr.text(((W-tw)/2,235),sub,font=font_sm,fill=(170,180,205))
    proc.stdin.write(np.asarray(img).tobytes())
proc.stdin.close(); proc.wait()
print('balls',len(balls))
