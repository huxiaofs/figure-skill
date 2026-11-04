import sys; import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
import pikepdf
from pdfstream import open_pdf, mat_mul
pdf,pg,H=open_pdf(sys.argv[1]); ops=list(pikepdf.parse_content_stream(pg))
ctm=(1,0,0,1,0,0); st=[]
S=dict(fill=(0,0,0),stroke=(0,0,0),lw=1,dash=None,cap=0,join=0)
P=lambda x,y:(x*ctm[0]+y*ctm[2]+ctm[4], x*ctm[1]+y*ctm[3]+ctm[5])
pts=[];segs=[];first=None;fresh=True;clip=False
out=[]
def col(o):
    v=[round(float(x),3) for x in o]; return tuple(v*3) if len(v)==1 else tuple(v)
for i,(o,op) in enumerate(ops):
    s=str(op)
    if s=='q': st.append((ctm,dict(S)))
    elif s=='Q': ctm,S=st.pop()
    elif s=='cm': ctm=mat_mul(tuple(float(x) for x in o),ctm)
    elif s=='rg': S['fill']=col(o)
    elif s=='g': S['fill']=col(o)
    elif s=='k':
        c_,m_,y_,k_=[float(x) for x in o]; S['fill']=tuple(round((1-v)*(1-k_),3) for v in (c_,m_,y_))
    elif s=='K':
        c_,m_,y_,k_=[float(x) for x in o]; S['stroke']=tuple(round((1-v)*(1-k_),3) for v in (c_,m_,y_))
    elif s=='RG': S['stroke']=col(o)
    elif s=='G': S['stroke']=col(o)
    elif s=='w': S['lw']=float(o[0])
    elif s=='J': S['cap']=int(o[0])
    elif s=='j': S['join']=int(o[0])
    elif s=='d': S['dash']=[round(float(x),3) for x in o[0]]
    elif s in('m','l','c','re'):
        if fresh: pts=[];segs=[];first=i;fresh=False;raw=[]
        v=list(map(float,o)); raw.append((s,[round(t,2) for t in v]))
        if s in('m','l'): pts.append(P(v[0],v[1]))
        elif s=='c': pts+=[P(v[0],v[1]),P(v[2],v[3]),P(v[4],v[5])]
        else: pts+=[P(v[0],v[1]),P(v[0]+v[2],v[1]+v[3])]
        segs.append(s)
    elif s=='W' or s=='W*': clip=True
    elif s in('S','s','f','F','f*','B','B*','b','n'):
        if pts and s!='n':
            xs=[p[0] for p in pts];ys=[p[1] for p in pts]
            sc=ctm[0]
            out.append(dict(i0=first,i1=i,paint=s,bbox=(min(xs),H-max(ys),max(xs),H-min(ys)),fill=S['fill'],stroke=S['stroke'],lw=round(S['lw']*abs(sc),3),dash=S['dash'],cap=S['cap'],join=S['join'],n=len(segs),segs=''.join(segs),raw=raw,ctm=tuple(round(x,3) for x in ctm)))
        fresh=True;clip=False
import json
for d in out:
    b=d['bbox']
    print("%d-%d %s bbox x%.2f-%.2f y%.2f-%.2f f=%s s=%s lw=%s dash=%s cap%d j%d n=%d ctm=%s %s"%(d['i0'],d['i1'],d['paint'],b[0],b[2],b[1],b[3],d['fill'] if d['paint'] in('f','B','F','f*','B*') else '-',d['stroke'] if d['paint'] in ('S','B','s','B*') else '-',d['lw'],d['dash'],d['cap'],d['join'],d['n'],d['ctm'][:4],d['segs'][:14]))
json.dump(out,open(sys.argv[2],'w'))
