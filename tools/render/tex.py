"""Texture maps for the solder mask, drawn from the manufacturing data (board.json, units 0.01 mm)."""
import json, numpy as np, cv2
b=json.load(open('/home/claude/v4-repo/tools/render/board.json')); S=72; W,H=int(59.2*S),int(24.5*S)
def pts(r): a=np.array(r,float).reshape(-1,2)/100; return np.stack([(a[:,0]+29.6)*S,(12.25-a[:,1])*S],1)
def draw(polys,img=None):
    img=np.zeros((H,W),np.uint8) if img is None else img; sh=4
    for p in polys:
        rings=p if isinstance(p[0],list) else [p]
        t=np.zeros((H,W),np.uint8); cv2.fillPoly(t,[np.round(pts(r)*(1<<sh)).astype(np.int32) for r in rings],255,cv2.LINE_AA,sh); img=np.maximum(img,t)
    return img
top=draw([p for v in b['top'].values() for p in v]); bot=draw([p for v in b['bottom'].values() for p in v]) if isinstance(b['bottom'],dict) else draw(b['bottom'])
silk=draw(b['silk']); via=np.zeros((H,W),np.uint8)
for x,y,d in b['holes']:
    if d<100: c=((x/100+29.6)*S,(12.25-y/100)*S); cv2.circle(via,(int(c[0]*16),int(c[1]*16)),int(.17*S*16),255,-1,cv2.LINE_AA,4)
rng=np.random.default_rng(3)
def maps(cop,sk,name):
    c=cv2.GaussianBlur(cop,(0,0),2.2).astype(np.float32)/255; v=cv2.GaussianBlur(via,(0,0),2.5).astype(np.float32)/255; s=cv2.GaussianBlur(sk,(0,0),.7).astype(np.float32)/255
    n=cv2.resize(rng.random((H//40,W//40)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)-.5
    bare=np.array([8,62,36],np.float32); over=np.array([15,96,52],np.float32)          # sRGB: mask over laminate, mask over copper
    a=bare+(over-bare)*c[...,None]; a*=(1+n[...,None]*.05); a*=(1-.45*v[...,None]); a=a*(1-s[...,None])+np.array([238,239,232],np.float32)*s[...,None]
    h=.62*cv2.GaussianBlur(cop,(0,0),3.4).astype(np.float32)/255-.5*v+.22*cv2.GaussianBlur(sk,(0,0),1.3).astype(np.float32)/255+.05*n; h=(h-h.min())/(h.max()-h.min())
    cv2.imwrite(f'{name}_a.png',np.clip(a[...,::-1],0,255).astype(np.uint8)); cv2.imwrite(f'{name}_h.png',(h*65535).astype(np.uint16)); cv2.imwrite(f'{name}_s.png',(s*255).astype(np.uint8))
maps(top,silk,'top'); maps(bot,silk*0,'bot'); print(W,H)
