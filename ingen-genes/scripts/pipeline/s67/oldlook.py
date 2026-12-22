"""py -3 oldlook.py <old generator> <species> <scale>: sizes and quick look of the 2.0.66 model"""
import sys, importlib
import kit67
from kit67 import *
from fast import *
from view import views, OUT
import far_kit as K
O=importlib.import_module(sys.argv[1]); keep=D.Model.pack; D.Model.pack=kit67.PACK0; m=K.fit_ground(O.build,getattr(O,"HIP",getattr(K,"HIP",36)))[0]; D.Model.pack=keep
a,b=m.bounds(); k=float(sys.argv[3]); print("len",(b[2]-a[2])*k/16,"h",b[1]*k/16,"w",(b[0]-a[0])*k/16,"hip","")
S=Image.new("RGB",(2000,1240))
for n,(tx,v) in enumerate((("male_forest","side"),("male_forest","q"),("female_forest","q"),("male_desert","q"))):
    S.paste(shot(faces(m),Image.open(f"antes/assets/textures/entity/{sys.argv[2]}/{tx}.png"),**views(m)[v]),(n%2*1000,n//2*620))
S.save(OUT/f"old_{sys.argv[2]}.png")
