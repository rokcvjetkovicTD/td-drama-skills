"""Burn a clip's captions again, ONCE, on its clean picture, with a row added or retimed and everything else exactly as
in the approved clip (C20_TRAKTOR_DE, 2026-12-22: a caption added for a phrase the model said twice; captions held to
the end of a product name). Captions are never laid over an already captioned clip.
For a row that is only ADDED or lengthened on frames that carry no caption, caps_patch.py is the better tool: it
keeps every other frame of the approved clip bit-identical. Use this one when a caption's words change or one goes away.

    python3 caps_reburn.py <clip_id> <clean.mp4> <approved.mp4> <rows.json> <out.mp4> [new_clean.mp4]     (from the ad folder)

[new_clean.mp4]: burn on this picture instead, when a shot of the clip was replaced (same length; <clean.mp4> is still
the picture the approved clip was finished from, so its captions can be found).

rows.json: one item per caption of the approved clip, in order: {"text": "line one\\Nline two", "t0": 4.35, "t1": 7.07}
(t0, t1: about when it shows, in seconds of the clip; they only tell the rows apart) with optional "f0" / "f1" to give
it a new first or last frame, and {"new": true, "text": ..., "f0": .., "f1": .., "y": 1267} for an added row (frames of
the clip at 24 fps; y in the 1920-high caption space, 1267 is the default height).
The approved clip's captions are found in its pixels against the clean picture (frames and height of each row; a row
that does not sit at the default height gets its exact height by trying every height near it on one frame). The sound
is copied from the approved clip. The report lists the rows and how many frames of an unchanged caption differ from
the approved clip: it must be 0 (a few frames with under 5 percent of the text's pixels are encoding noise)."""
import cv2, numpy as np, json, math, subprocess, sys, os
cid,clean,app,rowsf,out=sys.argv[1:6]
onto=sys.argv[6] if len(sys.argv)>6 else clean      # the picture to burn on, when a shot of the clip has been replaced
FD=os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),'drama-ad','assets','fonts')   # the team's fonts, wherever the repo lives
HEAD="""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: TV,Inter Medium,54,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,0,0,1,2.6,1.2,2,90,90,630,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
def masks(fin,cl,n=None):
    a,b=cv2.VideoCapture(fin),cv2.VideoCapture(cl); M=[]
    while True:
        oa,fa=a.read(); ob,fb=b.read()
        if not oa or not ob or (n and len(M)>=n): break
        H=fa.shape[0]; d=cv2.absdiff(cv2.cvtColor(fa,cv2.COLOR_BGR2GRAY),cv2.cvtColor(fb,cv2.COLOR_BGR2GRAY)); m=(d>60); m[:int(H*0.15)]=False; M.append(m)
    return M
def rows_of(M):
    rows=[]; cur=None; H=M[0].shape[0]
    for i,m in enumerate(M):
        ys=np.where(m.sum(1)>6)[0]
        if len(ys)>4:
            top,bot=ys.min()/H,ys.max()/H
            if cur and abs(cur[2]-top)<0.03 and abs(cur[3]-bot)<0.03 and i-cur[1]<=2: cur[1]=i; cur[2]=min(cur[2],top); cur[3]=max(cur[3],bot)
            else:
                if cur: rows.append(cur)
                cur=[i,i,top,bot]
    if cur: rows.append(cur)
    return [r for r in rows if r[1]-r[0]>=6]
def ts(t):
    cs=int(round(t*100)); return f"{cs//360000}:{(cs//6000)%60:02d}:{(cs//100)%60:02d}.{cs%100:02d}"
nf=int(subprocess.run(['ffprobe','-v','error','-select_streams','v','-count_packets','-show_entries','stream=nb_read_packets','-of','csv=p=0',app],capture_output=True,text=True).stdout.strip())
MA=masks(app,clean); det=rows_of(MA); spec=json.load(open(rowsf)); old=[s for s in spec if not s.get('new')]
rows=[]; F={k:[] for k in range(len(old))}            # frames of every given row, from the captions found in the approved clip
for d in det:
    a,b=d[0]/24,(d[1]+1)/24
    ks=[k for k,s_ in enumerate(old) if min(b,s_['t1'])-max(a,s_['t0'])>0.2]
    if not ks: ks=[min(range(len(old)),key=lambda k: abs((old[k]['t0']+old[k]['t1'])/2-(a+b)/2))]
    for n,k in enumerate(ks):                          # two captions with no empty frame between them were found as one: cut at the next one's start
        f0=d[0] if n==0 else math.ceil(old[k]['t0']*24-1e-6)
        f1=d[1] if n==len(ks)-1 else math.ceil(old[ks[n+1]]['t0']*24-1e-6)-1
        F[k].append((f0,f1,d[2],d[3]))
assert all(F[k] for k in F), f"no caption found for rows {[old[k]['text'][:25] for k in F if not F[k]]}"
k=0
for s_ in spec:
    if s_.get('new'): rows.append(dict(f0=s_['f0'],f1=s_['f1'],y=s_.get('y',1267),text=s_['text'],new=True,changed=True)); continue
    f0=min(x[0] for x in F[k]); f1=max(x[1] for x in F[k]); d=[f0,f1,min(x[2] for x in F[k]),max(x[3] for x in F[k])]
    rows.append(dict(f0=s_.get('f0',f0),f1=s_.get('f1',f1),y=1267,text=s_['text'],new=False,changed=('f0' in s_ or 'f1' in s_),det=d)); k+=1
def burn():
    ev=""
    for r in sorted(rows,key=lambda r:r['f0']):
        S=math.floor(r['f0']/24*100)/100; E=math.floor((r['f1']+1)/24*100)/100
        ev+="Dialogue: 0,%s,%s,TV,,0,0,0,,{\\an2\\pos(540,%d)}%s\n"%(ts(S),ts(E),r['y'],r['text'])
    open(f'tmp/{cid}_reburn.ass','w').write(HEAD+ev)
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',onto,'-frames:v',str(nf),'-vf',f"ass=tmp/{cid}_reburn.ass:fontsdir={FD}",'-an','-c:v','libx264','-crf','17','-preset','medium','-pix_fmt','yuv420p',f'tmp/{cid}_reburn_v.mp4'],check=True)
    return masks(f'tmp/{cid}_reburn_v.mp4',onto,nf)
def best_y(r):
    """the exact height of a caption that does not sit at the default: try every height near the estimate on one frame"""
    d=r['det']; mid=(max(d[0],r['f0'])+min(d[1],r['f1']))//2; H=MA[mid].shape[0]
    cap=cv2.VideoCapture(clean); cap.set(1,mid); ok,cf=cap.read(); cv2.imwrite(f'tmp/{cid}_cal.png',cf)
    ya=np.where(MA[mid].sum(1)>6)[0]; est=1267
    if len(ya)>4: est=int(round((ya.max()/H+0.004)*1920))
    best=None
    for y in range(est-14,est+15):
        open(f'tmp/{cid}_cal.ass','w').write(HEAD+"Dialogue: 0,0:00:00.00,0:00:05.00,TV,,0,0,0,,{\\an2\\pos(540,%d)}%s\n"%(y,r['text']))
        subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',f'tmp/{cid}_cal.png','-vf',f"ass=tmp/{cid}_cal.ass:fontsdir={FD}",'-frames:v','1',f'tmp/{cid}_cal_o.png'],check=True)
        o=cv2.imread(f'tmp/{cid}_cal_o.png'); m=cv2.absdiff(cv2.cvtColor(o,cv2.COLOR_BGR2GRAY),cv2.cvtColor(cf,cv2.COLOR_BGR2GRAY))>60; m[:int(H*0.15)]=False
        x=int(np.logical_xor(m,MA[mid]).sum())
        if best is None or x<best[0]: best=(x,y)
    return best[1]
MB=burn()
for r in rows:
    if r['new']: continue
    d=r['det']; mid=(max(d[0],r['f0'])+min(d[1],r['f1']))//2
    if np.logical_xor(MA[mid],MB[mid]).sum()>300: r['y']=best_y(r)
MB=burn()
subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',f'tmp/{cid}_reburn_v.mp4','-i',app,'-map','0:v','-map','1:a','-c','copy',out],check=True)
# report: every unchanged caption must sit on the same frames with the same pixels
bad=[]; H,W=MA[0].shape
for i in range(min(len(MA),len(MB))):
    ch=any(r['changed'] and min(r['f0'],r.get('det',[r['f0']])[0])<=i<=max(r['f1'],r.get('det',[0,r['f1']])[1]) for r in rows)
    x=int(np.logical_xor(MA[i],MB[i]).sum())
    if x>120 and not ch: bad.append((i,x))
print(f"{cid}: {len(old)} captions in the approved clip, {len(rows)} burned now; frames {nf}; y of rows {sorted(set(r['y'] for r in rows))}")
print("  rows:",[(r['f0'],r['f1'],r['y']) for r in rows])
print("  changed:",[(r['text'][:28],r['f0'],r['f1']) for r in rows if r['changed']])
print("  frames where an unchanged caption differs from the approved clip:",len(bad),bad[:8])
