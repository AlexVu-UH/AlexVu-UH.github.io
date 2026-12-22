"""Sharp frames for the zoom: every second turning view, twice the size, plus the board fully apart."""
import os, sys, time; exec(open('/home/claude/v5/scene.py').read())
D='/home/claude/v5/frz/'; os.makedirs(D,exist_ok=True); W,H,SPP=2080,1300,11
def go(f):
    if os.path.exists(D+f): return
    t=time.time(); shot(D+'tmp.png',W,H,SPP); os.rename(D+'tmp.png',D+f); print('DONE',f,round(time.time()-t),flush=True)
apart(0)
for i in [0,20,8,32,4,36,12,28,16,24,2,38,6,34,10,30,14,26,18,22]:
    look(-28+9*i,34,207,(0,0,3)); go(f'z{i:02d}.png')
m=apart(1); look(-28,24,300,(0,0,m)); go('zo.png')
