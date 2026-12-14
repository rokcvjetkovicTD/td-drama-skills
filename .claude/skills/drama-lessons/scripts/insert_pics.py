"""insert_pics.py <clip> t0:t1:SRC:src_t0 [...]: picture-only inserts into tmp/<clip>_TV.mp4 (sound stays), frame exact.
The original is kept once as tmp/<clip>_TV_preins.mp4 and every run starts from it."""
import os, shutil, subprocess, sys
c = sys.argv[1]; src0 = f'tmp/{c}_TV_preins.mp4'
if not os.path.exists(src0): shutil.copy(f'tmp/{c}_TV.mp4', src0)
nb = int(subprocess.run(['ffprobe','-v','error','-count_packets','-select_streams','v:0','-show_entries','stream=nb_read_packets','-of','csv=p=0',src0],capture_output=True,text=True).stdout.strip().strip(','))
ins = []
for a in sys.argv[2:]:
    t0, t1, s, st = a.split(':'); ins.append((round(float(t0)*24), round(float(t1)*24), s, round(float(st)*24)))
ins.sort(); inputs = ['-i', src0]; fc = []; parts = []; pos = 0; srcs = {}
for k0, k1, s, sk in ins:
    if s not in srcs: srcs[s] = len(srcs) + 1; inputs += ['-i', f'tmp/{s}_TV.mp4' if not os.path.exists(f'tmp/{s}_TV_preins.mp4') else f'tmp/{s}_TV_preins.mp4']
    parts.append((0, pos, k0)); parts.append((srcs[s], sk, sk + k1 - k0)); pos = k1
parts.append((0, pos, nb))
n0 = sum(1 for p in parts if p[0] == 0)
fc.append(f"[0:v]split={n0}" + ''.join(f'[m{i}]' for i in range(n0)))
labels = []; mi = 0
for j, (i, a, b) in enumerate(parts):
    lab = f'm{mi}' if i == 0 else f'{i}:v'
    if i == 0: mi += 1
    fc.append(f"[{lab}]trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS,scale=480:854,setsar=1,format=yuv420p[p{j}]"); labels.append(f'[p{j}]')
fc.append(''.join(labels) + f"concat=n={len(parts)}:v=1:a=0[v]")
subprocess.run(['ffmpeg','-v','error','-y',*inputs,'-filter_complex',';'.join(fc),'-map','[v]','-map','0:a','-r','24','-c:v','libx264','-crf','16','-c:a','copy',f'tmp/{c}_TV.mp4'],check=True)
out = int(subprocess.run(['ffprobe','-v','error','-count_packets','-select_streams','v:0','-show_entries','stream=nb_read_packets','-of','csv=p=0',f'tmp/{c}_TV.mp4'],capture_output=True,text=True).stdout.strip().strip(','))
print(c, 'inserts', [(k0/24, k1/24, s) for k0, k1, s, _ in ins], 'frames', nb, '->', out)
