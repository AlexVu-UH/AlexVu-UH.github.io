import os; exec(open('/home/claude/v5/scene.py').read())
D='/home/claude/v5/fr/'; W,H=1120,700
def go(f,*a):
    if not os.path.exists(D+f): shot(D+f,*a)
def dof(on,fs=2.2,obj=None):
    cam.dof.use_dof=bool(on)
    if on: cam.dof.aperture_fstop=fs; cam.dof.focus_distance=on
apart(0); look(-28,34,207,(0,0,3)); go('hero.png',1920,1200,72)
look(-28,34,207,(0,0,3)); go('spin00.png',W,H,28)
def ex(i,n=18): k=i/n; m=apart(k); s=k*k*(3-2*k); look(-28,34-10*s,207+93*s,(0,0,3*(1-s)+m*s)); go(f'open{i:02d}.png',W,H,28)
ex(18); ex(9)
apart(0)
for i in list(range(0,40,4))+[j for j in range(40) if j%4]: look(-28+9*i,34,207,(0,0,3)); go(f'spin{i:02d}.png',W,H,28)
for i in range(1,18): ex(i)
apart(0)
look(-24,30,74,(-10.5,-1,1)); dof(73,1.6); go('macro-chip.png',1600,1000,72)
look(34,24,92,(12,1,4)); dof(90,1.8); go('macro-out.png',1600,1000,72)
dof(0); cam.type='ORTHO'; cam.ortho_scale=66; look(0,89.9,200,(0,0,0)); go('top.png',1800,820,64)
