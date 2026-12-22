"""Blender frames -> transparent WebP. Missing frames borrow the nearest finished one so the page can be tested while rendering."""
from PIL import Image; import numpy as np, os, json, sys
F='/home/claude/v5/fr/'; R='/home/claude/v4-repo/assets/'; os.makedirs(R+'spin',exist_ok=True); N,M=40,18
sys.path.insert(0,'/home/claude/v5/build'); import imgs
def soft(im,m=.2):
    """Fade the shadow to nothing at the picture edge, so there is no visible box."""
    a=np.asarray(im).copy(); h,w=a.shape[:2]; k=int(w*m); x=np.clip(np.minimum(np.arange(w),np.arange(w)[::-1])/k,0,1); y=np.clip(np.minimum(np.arange(h),np.arange(h)[::-1])/k,0,1); g=np.outer(y,x); g=g*g*(3-2*g)
    al=a[...,3].astype(float); solid=al>235; a[...,3]=np.where(solid,al,np.maximum(0,(al-10)*g*1.06)); return Image.fromarray(a)
def near(p,i,n,wrap):
    c=[j for j in range(n+(0 if wrap else 1)) if os.path.exists(f'{F}{p}{j:02d}.png')]; return min(c,key=lambda j:min(abs(j-i),n-abs(j-i)) if wrap else abs(j-i))
def put(src,dst,w,q): 
    im=soft(Image.open(src).convert('RGBA')); im.resize((w,round(im.height*w/im.width)),Image.LANCZOS).save(dst,quality=q,method=4,alpha_quality=100)
tot=0
for i in range(N): d=f'{R}spin/s{i:02d}.webp'; put(f'{F}spin{near("spin",i,N,True):02d}.png',d,1040,74); tot+=os.path.getsize(d)
for i in range(1,M+1): d=f'{R}spin/o{i:02d}.webp'; put(f'{F}open{near("open",i,M,False):02d}.png' if any(f.startswith('open') for f in os.listdir(F)) else F+'spin00.png',d,1040,74); tot+=os.path.getsize(d)
json.dump(dict(spin=N,open=M),open(R+'spin/frames.json','w')); print('frames KB',tot//1024)
h=soft(Image.open(F+'hero.png').convert('RGBA')); 
for w in (1600,1040,640): h.resize((w,round(h.height*w/h.width)),Image.LANCZOS).save(f'{R}img/board-{w}.webp',quality=80,method=6,alpha_quality=100)
def flat(src,name,scale=1,dy=0):
    im=soft(Image.open(src).convert('RGBA')); W,H=1400,875; bg=Image.new('RGBA',(W,H)); g=np.linspace(0,1,H)[:,None,None]*np.ones((1,W,1)); c=np.array([232,239,249])*(1-g)+np.array([246,248,251])*g; bg=Image.fromarray(np.dstack([c,np.full((H,W),255)]).astype('uint8'))
    k=min(W/im.width,H/im.height)*scale; im=im.resize((round(im.width*k),round(im.height*k)),Image.LANCZOS); bg.alpha_composite(im,((W-im.width)//2,max(0,(H-im.height)//2+dy))) if im.width<=W and im.height<=H else bg.alpha_composite(im.crop(((im.width-W)//2,(im.height-H)//2,(im.width+W)//2,(im.height+H)//2)))
    imgs.save(bg.convert('RGB'),name,[1400,800,480],80)
flat(F+'hero.png','c-board',1.0); flat(F+'open18.png' if os.path.exists(F+'open18.png') else F+'hero.png','c-board-open',1.0,20)
flat(F+('macro-chip.png' if os.path.exists(F+'macro-chip.png') else 'hero.png'),'c-board-chip'); flat(F+('top.png' if os.path.exists(F+'top.png') else 'hero.png'),'c-board-top',.94)
if os.path.exists(F+'macro-out.png'): flat(F+'macro-out.png','c-board-out')
print({f:os.path.getsize(R+'img/'+f)//1024 for f in os.listdir(R+'img') if 'board' in f})
