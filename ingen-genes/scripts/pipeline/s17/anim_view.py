"""2.0.17 QA: every generated animation at t=0 and t=0.5 (rotations + position keys, ground line in green),
HD texture.  py -3 s17/anim_view.py <species>  -> docs/audit/s17/anim_<species>.png"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parent / "s16")]
import numpy as np
from PIL import Image, ImageDraw
import species as S, paint_hd as PH, preview as PV, geckolib_export as G, blender_audit as BA
sp=sys.argv[1]
m={f.__name__:f for f in S.ALL}[sp]().finalize()
tex=PH.PainterHD(m,'forest',True).paint()
an=G.make_animations(m)['animations']
ims=[]
for name in an:
    short=name.split('.')[-1]
    L=an[name]['animation_length']
    for frac in (0.0,0.5):
        rot,pos=BA.pose_from_anim(an[name],L*frac)
        im=PV.render(m,tex,0,5,5,1.0,pose=rot,pos=pos,size=(300,240),ground=True)
        t=Image.new('RGB',(300,240),(30,32,38)); t.paste(im,((300-im.width)//2,(240-im.height)//2))
        ImageDraw.Draw(t).text((4,4),f'{short} t={frac}',fill=(255,255,0)); ims.append(t)
cols=4; rows=(len(ims)+cols-1)//cols
g=Image.new('RGB',(300*cols,240*rows))
for i,t in enumerate(ims): g.paste(t,((i%cols)*300,(i//cols)*240))
out = HERE.parent.parent.parent / 'docs' / 'audit' / 's17'
out.mkdir(parents=True, exist_ok=True)
g.save(out / f'anim_{sp}.png')
