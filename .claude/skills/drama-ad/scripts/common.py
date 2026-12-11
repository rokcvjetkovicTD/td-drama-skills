"""Shared settings for every drama-ad script.
The ad folder (project) holds lines.json, project.json, takes/, scenes/, clips/, sfx/, out/.
Set DRAMA_PROJECT to the ad folder (default: current directory)."""
import json, os, re, subprocess, sys
import numpy as np

if __name__ != "__main__" and len(sys.argv) == 1 and getattr(sys.modules.get("__main__"), "__doc__", None):
    print(sys.modules["__main__"].__doc__); raise SystemExit(1)   # a tool run with no arguments prints its usage

SKILL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECT = os.path.abspath(os.environ.get('DRAMA_PROJECT', os.getcwd()))
FONT_DIR = os.path.join(SKILL_DIR, 'assets', 'fonts')
FACE_MODEL = os.path.join(SKILL_DIR, 'assets', 'models', 'face_landmarker.task')
TMP = os.path.join(PROJECT, 'tmp'); os.makedirs(TMP, exist_ok=True)

def project():
    p = os.path.join(PROJECT, 'project.json')
    return json.load(open(p)) if os.path.exists(p) else {}

def __getattr__(name):
    """LANG: ISO code of the script language (de, hu, fr, ...) from DRAMA_LANG or project.json. No silent default."""
    if name == 'LANG':
        l = os.environ.get('DRAMA_LANG') or project().get('lang')
        if not l: raise SystemExit(f"No language: {os.path.join(PROJECT, 'project.json')} needs \"lang\". Run the tools from the ad folder.")
        return l
    raise AttributeError(name)

def lines():
    """lines.json: {"1": {"n":1, "name":"Sabine", "text":"script words", "spoken":"[tags] words as spoken", ...}}"""
    return {int(k): v for k, v in json.load(open(os.path.join(PROJECT, 'lines.json'))).items()}

def _num(m):
    try:
        from num2words import num2words
        return num2words(int(m.group()), lang=__getattr__('LANG'))
    except Exception:
        return m.group()

def nw(w):
    """normalise one word for comparison: lower case, numbers spelled out in the script language, letters only"""
    w = w.lower()
    w = re.sub(r"(?<=\d)[.,](?=\d{3}\b)", "", w)            # 3.000 -> 3000
    w = re.sub(r"\d+", _num, w)
    return re.sub(r"[\W\d_]+", "", w)

def load_audio(f, sr=48000, start=None, dur=None):
    cmd = ['ffmpeg', '-v', 'error'] + (['-ss', str(start)] if start is not None else []) + (['-t', str(dur)] if dur else []) + \
          ['-i', f, '-vn', '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32).astype(np.float64)

def duration(f):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f],
                                capture_output=True, text=True).stdout)

def el_key():
    """the editor's ElevenLabs key (company workspace credits): ELEVENLABS_API_KEY (set in ~/.claude/settings.json "env"). Never print it."""
    k = os.environ.get('ELEVENLABS_API_KEY', '').strip()
    if not k: raise SystemExit("Missing ElevenLabs key: ELEVENLABS_API_KEY is not set (see the team setup instructions).")
    return k
