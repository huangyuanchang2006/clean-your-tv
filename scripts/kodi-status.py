"""Read Kodi playback telemetry and aggregate library data. Never print media names."""
from pathlib import Path
import os,subprocess,re,sys,collections,sqlite3,tempfile
os.umask(0o077)
def read(command):
    return subprocess.check_output(['adb','-s',sys.argv[1],'exec-out',command],stderr=subprocess.DEVNULL,timeout=40)
def txt(command):return read(command).decode('utf-8','replace')
if txt('getprop ro.product.device').strip()!='mulan':raise SystemExit('Unexpected TV')
base='/sdcard/Android/data/org.xbmc.kodi/files/.kodi/'
state=txt('dumpsys media_session')
print('Kodi foreground:', 'org.xbmc.kodi' in txt('dumpsys window windows | grep mCurrentFocus'))
print('Playing session present:',bool(re.search('state=PlaybackState .state=3',state)))
print('RAM KiB:',txt('dumpsys meminfo org.xbmc.kodi | grep "TOTAL:"; grep MemAvailable /proc/meminfo').strip())
log=txt('cat '+base+'temp/kodi.log')
print('Open requests via study / USB:',sum('VideoPlayer::OpenFile' in x and 'playlists/video/English' in x for x in log.splitlines()),sum('VideoPlayer::OpenFile' in x and '/storage/' in x for x in log.splitlines()))
print('Decoder types',set(re.findall(r'OMX\.[a-zA-Z0-9_]+\.(?:video\.)?decoder\.[a-zA-Z0-9_.]+',log)))
print('Error components',collections.Counter(re.findall(r'error <[^>]+>: ([a-zA-Z0-9]+::[a-zA-Z0-9]+)',log)))
with tempfile.TemporaryDirectory() as d:
    for name in ('MyVideos131.db','Textures13.db','ViewModes6.db'):
        p=Path(d)/name
        p.write_bytes(read('cat '+base+'userdata/Database/'+name))
        with sqlite3.connect('file:'+str(p)+'?mode=ro&immutable=1',uri=True) as db:
            if name.startswith('My'):
                print('Resume marks, max seconds:',db.execute('select count(*),round(max(timeInSeconds)) from bookmark where type=1').fetchone())
                print('Stored media stream types:',db.execute('select iStreamType,count(*),group_concat(distinct strVideoCodec),group_concat(distinct strAudioCodec) from streamdetails group by iStreamType').fetchall())
                print('English references with resume marks:',db.execute("select count(*) from bookmark b join files f using(idFile) join path p using(idPath) where b.type=1 and (p.strPath like '%playlists/video/English/%' or f.strFilename like '%.strm')").fetchone()[0])
            elif name.startswith('Tex'):
                print('Local video thumbnails:',db.execute("select count(*) from texture where url like '%video@%' or url like '%thumb.jpg%' or url like '%poster.jpg%'").fetchone()[0])
            else:
                print('Study view modes:',db.execute("select viewMode,count(*) from view where path like '%playlists/video/English%' group by viewMode").fetchall())
