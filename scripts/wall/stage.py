"""Prepare local Kodi add-on data from a stopped, backed-up profile. No writes to source media."""
import json,sys,sqlite3,shutil,urllib.parse
from pathlib import Path
base=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(base/'kodi/plugin.video.cytusb'))
from catalog import key,write
def prepare(snapshot,out):
    data=snapshot/'Database'
    out.mkdir(parents=True,exist_ok=True)
    live={}
    with sqlite3.connect('file:'+str(data/'MyVideos131.db')+'?mode=ro',uri=True) as db:
        assert db.execute('pragma quick_check').fetchone()==('ok',)
        for path,name in db.execute("SELECT p.strPath,f.strFilename FROM files f JOIN path p USING(idPath) JOIN bookmark b USING(idFile) WHERE b.type=1 AND f.strFilename LIKE '%.strm'"):
            if not path.startswith('special://profile/playlists/video/English/'):continue
            ref=snapshot/path[len('special://profile/'):]/name
            assert snapshot.resolve() in ref.resolve().parents
            live[key(ref.read_text().strip())]=path+name
    cache={}
    with sqlite3.connect('file:'+str(data/'Textures13.db')+'?mode=ro',uri=True) as db:
        for url,cached in db.execute("SELECT url,cachedurl FROM texture WHERE url LIKE 'image://video@%'"):
            if (snapshot/'Thumbnails'/cached).is_file():
                cache[key(urllib.parse.unquote(url[14:].strip('/')))]=url
    write(out/'legacy.json',live)
    write(out/'cached.json',cache)
    print('preserving legacy resume paths',len(live),'reusing native cached images',len(cache))
def enable(snapshot,out):
    source=snapshot/'Database'/'Addons33.db'
    target=out/source.name
    shutil.copy2(source,target)
    with sqlite3.connect(target) as db:
        assert db.execute('pragma integrity_check').fetchone()==('ok',)
        db.execute("INSERT INTO installed(addonID,enabled,installDate,origin,disabledReason) VALUES ('plugin.video.cytusb',1,datetime('now','localtime'),'',0)")
        db.commit()
        assert db.execute('pragma integrity_check').fetchone()==('ok',)
if __name__=='__main__':
    before,out=map(Path,sys.argv[1:3])
    prepare(before,out)
    enable(before,out)
