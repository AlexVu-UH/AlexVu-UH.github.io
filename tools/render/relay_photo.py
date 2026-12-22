"""Relay bench photo: straighten, crop, even the light. Nothing is added or removed inside the frame."""
import cv2, numpy as np
from PIL import Image, ImageOps
import imgs
im=ImageOps.exif_transpose(Image.open('/mnt/user-data/uploads/60065ba1-image.png')).convert('RGB').rotate(90,expand=True)
a=cv2.cvtColor(np.asarray(im),cv2.COLOR_RGB2BGR); k=a.shape[1]/1500
def grade(b):
    b=cv2.bilateralFilter(b,7,18,5); lab=cv2.cvtColor(b,cv2.COLOR_BGR2LAB); L=lab[...,0]
    base=cv2.GaussianBlur(cv2.resize(L,None,fx=.125,fy=.125),(0,0),45); base=cv2.resize(base,(L.shape[1],L.shape[0])).astype(np.float32)
    l=L.astype(np.float32)*(1+.22*np.clip((118-base)/118,-.5,1)); l=np.clip(l/255*1.06-.035,0,1)**.80  # lift the shadows, keep black black
    lab[...,0]=np.clip(l*255,0,255).astype(np.uint8); ab=lab[...,1:].astype(np.float32); m=(lab[...,0]>150)&(abs(ab-128).max(2)<16); c=np.median(ab[m],0) if m.sum()>500 else np.array([128,128]); ab=(ab-c)*1.07+128; lab[...,1:]=np.clip(ab,0,255).astype(np.uint8)
    o=cv2.cvtColor(lab,cv2.COLOR_LAB2BGR); return cv2.addWeighted(o,1.3,cv2.GaussianBlur(o,(0,0),1.4),-.3,0)
def warp(src,dst,size):
    H=cv2.getPerspectiveTransform(np.float32(src)*k,np.float32(dst)); return cv2.warpPerspective(a,H,size,flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE)
# whole bench: the breadboard's four corners become a true rectangle
x0,y0,W,Hh=250,238,745,840
full=warp([(285,205),(985,215),(980,1048),(190,1020)],[((x0+dx)*k,(y0+dy)*k) for dx,dy in((0,0),(W,0),(W,Hh),(0,Hh))],(int(1500*k),int(1125*k)))
cv2.imwrite('relay-full.png',grade(full))
# LaunchPad square on
lp=warp([(990,330),(1232,303),(1302,625),(1050,658)],[(v[0]*1,v[1]*1) for v in((560,170),(1050,170),(1050,810),(560,810))],(1500,980)); cv2.imwrite('relay-lp.png',grade(lp))
F,P=(Image.open(f+'.png').convert('RGB') for f in('relay-full','relay-lp')); q=F.width/1300; r=P.width/1300
def cut(i,z,x,y,w): return i.crop(tuple(round(v*z) for v in(x,y,x+w,y+w/1.6)))
A=cut(F,q,146,14,1026); B=cut(P,r,122,70,1024); C=cut(F,q,163,218,452)
for i,n in((A,'relay-bench'),(B,'relay-launchpad'),(C,'relay-parts')): imgs.save(i,'c-'+n,[1400,800,480],78)
imgs.save(F.crop((round(60*q),round(14*q),round(1180*q),round(944*q))),'relay-bench',[1600],80)
S=Image.new('RGB',(1250,1200),'white'); S.paste(A.resize((1250,781)),(0,0)); S.paste(B.resize((620,388)),(0,790)); S.paste(C.resize((620,388)),(630,790)); S.save('/tmp/rd/shots/chk.png')
