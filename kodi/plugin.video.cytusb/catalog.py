"""Local, read-only USB discovery. All output is in the Kodi profile."""
import collections
import hashlib
import json
import os
import re
import tempfile
import unicodedata
from urllib.parse import quote

SKIP = {'android', 'lost.dir', 'system volume information', '$recycle.bin', 'recycler', '__macosx'}
VIDEO = set('mp4 m4v mkv mk3d mov webm avi mpg mpeg mpe ts m2ts mts m2v vob wmv asf flv f4v ogm ogv divx 3gp 3g2 3gpp rm rmvb h264 h265 hevc av1 mxf dv dat vro m1v mpv mpv2 m2t mod tod trp wtv dvr-ms rec'.split())
def volumes(base='/storage'):
    try:
        return sorted(entry.path for entry in os.scandir(base) if
                      re.fullmatch('[0-9A-Fa-f]+(?:-[0-9A-Fa-f]+)*', entry.name)
                      and entry.is_dir() and os.access(entry.path,os.R_OK))
    except OSError:
        return []

def natural(text):
    return tuple((0,int(a)) if a.isdecimal() and len(a)<64 else (1,a)
                 for a in re.split(r'(\d+)',unicodedata.normalize('NFKC',text).casefold()))

def title(path):
    stem=os.path.splitext(os.path.basename(path))[0]
    return re.sub(r'\s+', ' ', stem.replace('_',' ')).strip() or stem

def key(path):
    return hashlib.sha256(path.encode('utf-8')).hexdigest()[:20]

def image_url(path,version=''):
    # Kodi's existing texture cache uses lower-case percent escapes.
    encoded=re.sub('%[0-9A-F]{2}',lambda m:m.group().lower(),quote(path,safe='-_.!()'))
    return 'image://video@'+encoded+'/'+('transform?width=512&cyt='+version if version else '')

def read(path):
    try:
        with open(path,encoding='utf-8') as f: return json.load(f)
    except (OSError,ValueError): return {}

def write(path,data):
    folder=os.path.dirname(path)
    os.makedirs(folder,exist_ok=True)
    with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',dir=folder,delete=False) as f:
        json.dump(data,f,ensure_ascii=False,separators=(',',':'))
    os.replace(f.name,path)

def scan(roots,previous):
    history=dict(previous)
    rows=[]
    seen=set()
    for root in roots:
        for parent,dirs,files in os.walk(root,followlinks=False):
            dirs[:]=sorted(d for d in dirs if not d.startswith('.') and d.casefold() not in SKIP)
            for name in files:
                if name.startswith('.') or name.rpartition('.')[2].lower() not in VIDEO or '.' not in name: continue
                path=os.path.join(parent,name)
                if os.path.islink(path): continue
                try: st=os.stat(path)
                except OSError: continue
                if not st.st_size or not os.path.isfile(path): continue
                real=os.path.realpath(path)
                if real in seen: continue
                seen.add(real)
                signature=[st.st_size,int(st.st_mtime),st.st_ino]
                code=key(path)
                old=history.get(code)
                version=old.get('v','') if old else ''
                if old and old['s']!=signature:
                    version=key(repr(signature))
                history[code]={'s':signature,'v':version}
                rows.append((title(path),path,version))
    rows.sort(key=lambda a:(natural(a[0]),natural(a[1]),a[1]))
    totals=collections.Counter(t.casefold() for t,_,_ in rows)
    counts=collections.Counter()
    result=[]
    for t,path,v in rows:
        k=t.casefold()
        counts[k]+=1
        if totals[k]>1: t+=' · '+str(counts[k])
        result.append((t,path,v))
    return result,history
