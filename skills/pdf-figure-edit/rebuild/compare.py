"""compare.py ref.pdf new.pdf [dpi] -> per-region mean abs error + saves overlay (red=ref only, blue=new only)."""
import os
import sys, fitz, numpy as np
from PIL import Image
ref,new=sys.argv[1],sys.argv[2]; dpi=int(sys.argv[3]) if len(sys.argv)>3 else 200
def img(p):
    pm=fitz.open(p)[0].get_pixmap(dpi=dpi); a=np.frombuffer(pm.samples,np.uint8).reshape(pm.h,pm.w,pm.n)[...,:3]; return a
A,B=img(ref),img(new); print("sizes",A.shape,B.shape, "page pt", fitz.open(ref)[0].rect.br, fitz.open(new)[0].rect.br)
h=min(A.shape[0],B.shape[0]); w=min(A.shape[1],B.shape[1]); A,B=A[:h,:w].astype(int),B[:h,:w].astype(int)
d=np.abs(A-B).sum(axis=2)
print("mean abs diff / 765: %.4f ; px differing >120: %.2f%%"%(d.mean()/765,(d>120).mean()*100))
S=dpi/72
for name,(x0,y0,x1,y1) in {"(a)":(0,0,110,170),"(b) general":(110,0,345,46),"(b) behavior":(110,46,345,168),"reward":(342,66,402,121),"(c)":(405,0,505,168),"(d)":(0,176,505,258)}.items():
    r=d[int(y0*S):int(y1*S),int(x0*S):int(x1*S)]
    print("%-14s mean %.4f  >120: %.2f%%"%(name,r.mean()/765,(r>120).mean()*100))
ov=np.full(A.shape,255,np.uint8)
ra=(A.sum(axis=2)<600); rb=(B.sum(axis=2)<600)
ov[ra&~rb]=(255,0,0); ov[rb&~ra]=(0,90,255); ov[ra&rb]=(150,150,150)
Image.fromarray(ov).save(os.path.splitext(new)[0] + '_overlay.png')
