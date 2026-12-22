"""Pictures for v5: card crops (16:10) and large views, all WebP."""
from PIL import Image, ImageOps
import os
OUT='/home/claude/v4-repo/assets/img/'; M='/tmp/live2/assets/media/'; E='/home/claude/v4/build/'; F='/home/claude/v5/fr/'
def op(p): return ImageOps.exif_transpose(Image.open(p))
def save(im,name,ws,q=80):
    for w in ws:
        w=min(w,im.width); im.resize((w,round(im.height*w/im.width)),Image.LANCZOS).save(f'{OUT}{name}-{w}.webp',quality=q,method=6)
def card(p,name,cx=.5,cy=.5,z=1,q=76):
    im=op(p) if isinstance(p,str) else p; im=im.convert('RGB'); W,H=im.size; w=min(W,H*1.6)/z; h=w/1.6; x=min(max(0,cx*W-w/2),W-w); y=min(max(0,cy*H-h/2),H-h)
    c=im.crop((round(x),round(y),round(x+w),round(y+h))); save(c,'c-'+name,[1400,800,480],q)
if __name__=='__main__':
    im=op(E+'breaker-build-both-boards-e.png').convert('RGB'); save(im,'breaker-both',[1400,700])
    im=op(M+'buck-layout.jpg').convert('RGB'); save(im,'board-layout',[1400,700])
    card(E+'breaker-build-main-board-e.png','breaker-main',.5,.56); card(E+'breaker-build-indicator-board-e.png','breaker-lights',.42,.5,1.45); card(E+'breaker-build-both-boards-e.png','breaker-both',.42,.42)
    card(E+'opamp-bench-e.png','opamp-bench',.5,.7); card(E+'opamp-bench-e.png','opamp-supply',.5,.1); card(M+'basketball-finished.jpg','game-finished',.5,.56); card(M+'basketball-inside.jpg','game-inside',.55,.4); card(M+'basketball-cabinet.jpg','game-cabinet',.42,.42)
    card(E+'traffic-light-photo-e.png','lights-photo',.5,.62); card(M+'buck-layout.jpg','board-layout',.5,.5)
    for n in ('game','lights'): card(f'/home/claude/v5/build/card-{n}.png','v-'+n)
    card(E+'opamp-bench-e.png','opamp-chip',.52,.585,2.0); card(E+'traffic-light-photo-e.png','lights-close',.82,.80,1.75)
