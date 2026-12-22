"""Before a final goes out: every caption burned into it against every word heard in it (C20_TRAKTOR_DE, review
rejection of 2026-12-22: the model had said a phrase twice and only the second time had a caption; the reviewer:
"check the whole video before you send it").

    python3 caps_check.py [words file]          (from the ad folder)

Reads edl.json, tmp/asm_starts.json (written by roughcut.py) and tmp/clean_sources.json: {"S10": "raw/S10_t2.mp4", ...},
the un-captioned picture each clip was finished from (same frames from frame 0). The captions are found in the pixels
(finished clip against its clean picture), never taken from logs/<clip>_subs.log, which a later re-finish overwrites.
The words file is the final's transcript as  word[start-end] word[start-end] ...  (default tmp/final_words.txt:
faster-whisper medium with word_timestamps on the final's sound).
Prints: captions outside the 1:1 zone (21.9 to 78.1 percent of the height); words heard with no caption on screen within
0.45 s (a repeated or added phrase, a caption that starts late or leaves before the line ends); captions with no word
under them. Writes tmp/final_caps.json (start, end, top, bottom, clip). Fix a finding with caps_reburn.py."""
import cv2, numpy as np, json, re, os, sys
CLEAN=json.load(open('tmp/clean_sources.json'))
WORDS=sys.argv[1] if len(sys.argv)>1 else 'tmp/final_words.txt'
def rows_of(fin,cl):
    a,b=cv2.VideoCapture(fin),cv2.VideoCapture(cl); rows=[]; cur=None; i=0
    while True:
        oa,fa=a.read(); ob,fb=b.read()
        if not oa or not ob: break
        H,W=fa.shape[:2]
        d=cv2.absdiff(cv2.cvtColor(fa,cv2.COLOR_BGR2GRAY),cv2.cvtColor(fb,cv2.COLOR_BGR2GRAY)); m=(d>60).astype(np.uint8); m[:int(H*0.15)]=0
        ys=np.where(m.sum(1)>6)[0]
        if len(ys)>4:
            top,bot=ys.min()/H,ys.max()/H
            if cur and abs(cur[2]-top)<0.03 and abs(cur[3]-bot)<0.03 and i-cur[1]<=2: cur[1]=i; cur[2]=min(cur[2],top); cur[3]=max(cur[3],bot)
            else:
                if cur: rows.append(cur)
                cur=[i,i,top,bot]
        i+=1
    if cur: rows.append(cur)
    return [r for r in rows if r[1]-r[0]>=6],i
e=json.load(open('edl.json')); st=json.load(open('tmp/asm_starts.json')); caps=[]; cache={}
for (f,s,z),c in zip(st,e['clips']):
    n=os.path.basename(f)[:-4]
    if n not in cache: cache[n]=rows_of(c['file'],CLEAN[n])
    rows,nf=cache[n]
    for f0,f1,top,bot in rows:
        a=s+f0/24-c['in']; b=s+(f1+1)/24-c['in']
        if b<=s or a>=z: continue
        caps.append((max(a,s),min(b,z),top,bot,n))
json.dump(caps,open('tmp/final_caps.json','w'))
print('captions found:',len(caps),'| outside the 1:1 zone:',[(n,round(a,1),f"{top:.0%}-{bot:.0%}") for a,b,top,bot,n in caps if bot>0.781 or top<0.219])
W=[(m.group(1),float(m.group(2)),float(m.group(3))) for m in re.finditer(r'(\S+?)\[([\d.]+)-([\d.]+)\]',open(WORDS).read())]
un=[]
for w,a,b in W:
    mid=(a+b)/2
    if not any(x-0.45<=mid<=y+0.45 for x,y,_,_,_ in caps): un.append((w,round(a,2),round(b,2)))
grp=[]
for w,a,b in un:
    if grp and a-grp[-1][2]<1.0: grp[-1][0]+=' '+w; grp[-1][2]=b
    else: grp.append([w,a,b])
print('words heard without a caption on screen:',len(un))
for t,a,b in grp: print(f"  {int(a//60)}:{a%60:05.2f}-{int(b//60)}:{b%60:05.2f}  {t}")
gaps=[]
for (a,b,_,_,n) in caps:
    ws=[w for w,x,y in W if a-0.3<=(x+y)/2<=b+0.3]
    if not ws: gaps.append((n,round(a,1),round(b,1)))
print('captions with no word heard under them:',gaps)
