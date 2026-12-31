"""A stretch of a voice given another speaker's timbre, its words, timing and melody kept: for a sentence HappyWan spoke in the wrong person's voice (free, seconds; no take, no
generation, the lips stay in sync because the performance is the clip's own).

    python3 voice_to.py <source.wav|mp4>@<from>-<to> <out.wav> <target speaker's lines: file@from-to> [<more> ...]        16 kHz out, the length of the source stretch

kNN-VC (Baas, van Niekerk, Kamper 2023, MIT): every 20 ms of the source is replaced by the mean of the 4 nearest frames of the target's own lines (WavLM-Large, layer 6) and sounded
by the paper's HiFi-GAN. Weights only are loaded (weights_only=True, the sha256 checked); the network code is ours. 60 s or more of the target's clean lines from the same ad.
Then: voice_restore.py's restore() (Sidon, to 48 kHz), its match() to the same speaker's next words in the clip, the level of the old words, 30 ms fades, the ad's own chain; the vocoder
runs 2 ms early. C20_OMA_DE S23 (2026-12-31, a reviewer's rejection): speaker likeness 0.72 > 0.86 and 0.72 > 0.92, as the words beside them; every word, lag 0, PQ 7.57 > 7.79 and
7.51 > 7.56. voice_who.py finds such places. It changes who is heard: the editor hears before and after."""
import sys, os, hashlib, subprocess, numpy as np, torch, torch.nn as nn, torch.nn.functional as F
sys.path.insert(0,os.path.expanduser('~/.cache/td_voice/pkg')); W=os.path.expanduser('~/.cache/td_voice/knnvc'); torch.set_num_threads(4)
SHA={'WavLM-Large.pt':'6fb4b3c3e6aa567f0a997b30855859cb81528ee8078802af439f7b2da0bf100f','hifi.pt':'f924c7632c6eaf99004386d62293e124419e33582573552a6ae976eb88ed2dd5'}
URL='https://github.com/bshall/knn-vc/releases/download/v0.1/'; NAME={'hifi.pt':'prematch_g_02500000.pt'}
def ld(f):
    if not os.path.exists(f'{W}/{f}'): os.makedirs(W,exist_ok=True); subprocess.run(['curl','-sSLf','--retry','4','-m','900','-o',f'{W}/{f}.part',URL+NAME.get(f,f)],check=True); os.replace(f'{W}/{f}.part',f'{W}/{f}')
    assert hashlib.sha256(open(f'{W}/{f}','rb').read()).hexdigest()==SHA[f],f; return torch.load(f'{W}/{f}',map_location='cpu',weights_only=True)
def wavlm():
    from transformers import WavLMConfig, WavLMModel
    c=WavLMConfig(hidden_size=1024,num_hidden_layers=6,num_attention_heads=16,intermediate_size=4096,do_stable_layer_norm=True,feat_extract_norm='layer',conv_bias=False,num_buckets=320,max_bucket_distance=800,hidden_dropout=0.,attention_dropout=0.,activation_dropout=0.,feat_proj_dropout=0.,final_dropout=0.,layerdrop=0.,apply_spec_augment=False)
    m=WavLMModel(c).eval(); sd=m.state_dict(); new={}
    R=[('self_attn.k_proj','attention.k_proj'),('self_attn.v_proj','attention.v_proj'),('self_attn.q_proj','attention.q_proj'),('self_attn.out_proj','attention.out_proj'),('self_attn.grep_linear','attention.gru_rel_pos_linear'),('self_attn.relative_attention_bias','attention.rel_attn_embed'),('self_attn.grep_a','attention.gru_rel_pos_const'),('self_attn_layer_norm','layer_norm'),('fc1','feed_forward.intermediate_dense'),('fc2','feed_forward.output_dense')]
    for k,v in ld('WavLM-Large.pt')['model'].items():
        q=k
        if k.startswith('encoder.layers.'):
            if int(k.split('.')[2])>5: continue
            for a,b in R: 
                if a in q: q=q.replace(a,b); break
        elif k.startswith('post_extract_proj'): q=k.replace('post_extract_proj','feature_projection.projection')
        elif k.startswith('layer_norm.'): q='feature_projection.'+k
        elif k.startswith('encoder.pos_conv.0.'): q='encoder.pos_conv_embed.conv.'+k.split('.')[-1]; q=q if q in sd else q.replace('weight_g','parametrizations.weight.original0').replace('weight_v','parametrizations.weight.original1')
        elif k.startswith('feature_extractor.conv_layers.'): p=k.split('.'); q='.'.join(p[:3])+('.conv.weight' if p[3]=='0' else '.layer_norm.'+p[-1])
        elif k=='mask_emb': q='masked_spec_embed'
        new[q]=v
    miss,extra=m.load_state_dict(new,strict=False); assert not extra and all('masked' in x for x in miss),(miss[:5],extra[:5]); return m
class Res(nn.Module):
    def __init__(s,ch,k,d):
        super().__init__(); wn=nn.utils.weight_norm; s.convs1=nn.ModuleList([wn(nn.Conv1d(ch,ch,k,dilation=x,padding=(k*x-x)//2)) for x in d]); s.convs2=nn.ModuleList([wn(nn.Conv1d(ch,ch,k,padding=(k-1)//2)) for x in d])
    def forward(s,x):
        for a,b in zip(s.convs1,s.convs2): x=x+b(F.leaky_relu(a(F.leaky_relu(x,.1)),.1))
        return x
class Gen(nn.Module):
    def __init__(s):
        super().__init__(); wn=nn.utils.weight_norm; s.lin_pre=nn.Linear(1024,512); s.conv_pre=wn(nn.Conv1d(512,512,7,padding=3)); r,k=(10,8,2,2),(20,16,4,4)
        s.ups=nn.ModuleList([wn(nn.ConvTranspose1d(512//2**i,512//2**(i+1),kk,u,padding=(kk-u)//2)) for i,(u,kk) in enumerate(zip(r,k))]); s.resblocks=nn.ModuleList([Res(512//2**(i+1),kk,(1,3,5)) for i in range(4) for kk in (3,7,11)]); s.conv_post=wn(nn.Conv1d(32,1,7,padding=3))
    def forward(s,x):
        x=s.conv_pre(s.lin_pre(x).transpose(1,2))
        for i,u in enumerate(s.ups): x=u(F.leaky_relu(x,.1)); x=sum(s.resblocks[i*3+j](x) for j in range(3))/3
        return torch.tanh(s.conv_post(F.leaky_relu(x)))
_m={}
def models():
    if not _m:
        g=Gen().eval(); g.load_state_dict(ld('hifi.pt')['generator'],strict=True); _m.update(w=wavlm(),g=g)
    return _m['w'],_m['g']
@torch.inference_mode()
def feat(x): return models()[0](torch.tensor(x,dtype=torch.float32)[None],output_hidden_states=True).hidden_states[6][0]
@torch.inference_mode()
def convert(x,pool,k=4):
    q=feat(x); d=F.normalize(q,dim=1)@F.normalize(pool,dim=1).T; i=d.topk(k,1).indices; return models()[1](pool[i].mean(1)[None])[0,0].numpy()
def pcm(f,a=0,d=None): return np.frombuffer(subprocess.run(['ffmpeg','-nostdin','-v','error','-ss',f'{a:.4f}']+(['-t',f'{d:.4f}'] if d else [])+['-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32).copy()

if __name__=='__main__':
    import soundfile as sf
    def cut(q): f,r=q.rsplit('@',1); a,b=map(float,r.split('-')); return pcm(f,a,b-a)
    if len(sys.argv)<4: sys.exit(__doc__)
    x=cut(sys.argv[1]); y=convert(x,torch.cat([feat(cut(q)) for q in sys.argv[3:]])); y=np.pad(y,(0,max(0,len(x)-len(y))))[:len(x)]; sf.write(sys.argv[2],y,16000); print(sys.argv[2],round(len(y)/16000,2),'s')
