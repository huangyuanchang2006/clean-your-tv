"""Build a private, fixed, reviewed snapshot. This script only reads from adb."""
from pathlib import Path
import os,subprocess,re,json,sys,collections,xml.etree.ElementTree as ET
os.umask(0o077)
root=Path(__file__).resolve().parents[1]/'.local'/'kodi'
catalog=root/'reviewed.json'
out=root/'export'
def read(cmd):
    return subprocess.check_output(['adb','-s',sys.argv[1],'exec-out',cmd],timeout=60,stderr=subprocess.DEVNULL)
if read('getprop ro.product.device').strip()!=b'mulan':raise SystemExit('Unexpected TV')
vols=[x.split()[2] for x in read("sm list-volumes public").decode().splitlines() if len(x.split())==3 and x.split()[1]=='mounted' and re.fullmatch('[a-fA-F0-9-]+',x.split()[2])]
if len(vols)!=1: raise SystemExit('Select a single approved drive')
base='/storage/'+vols[0]+'/'
raw=read("find "+base+" -type f -iname '*.mp4' -exec stat -c '%s %Y %n' {} +").decode()
records={}
for r in raw.splitlines():
    size,stamp,path=r.split(' ',2)
    if not path.startswith(base) or not size.isnumeric() or not stamp.isnumeric() or any(c in path for c in '\r\n\0?#') or '..' in Path(path).parts: raise SystemExit('Unsupported path')
    if not Path(path).name.startswith('.'): records[path]=[int(size),int(stamp)]
if not catalog.exists():
    if sys.argv[2:]!=['--snapshot-666'] or len(records)!=666:raise SystemExit('Missing original approval snapshot')
    with catalog.open('x') as f: json.dump(records,f,ensure_ascii=False,indent=1,sort_keys=True)
approved=json.loads(catalog.read_text())
if not all(records.get(p)==a for p,a in approved.items()):raise SystemExit('Approved drive or files changed. Re-review required.')
if sys.argv[2:]==['--verify']:
    print(len(approved),'approved files with unchanged names, sizes and modification times;',len(records)-len(approved),'not indexed')
    sys.exit(0)
dirs=sorted({Path(p).parent for p in approved})
library=out/'playlists'/'video'
for category in ('English Learning','Documentaries','Family Movies'):
    (library/category.split()[0]).mkdir(exist_ok=True,parents=True)
for p in approved:
    src=Path(p)
    dst=library/'English'/('%02d - '%(dirs.index(src.parent)+1)+src.parent.name)/(src.stem+'.strm')
    dst.parent.mkdir(exist_ok=True)
    dst.write_text(p+'\n')
assert len(list((library/'English').rglob('*.strm')))==len(approved)
gui=ET.parse(root/'backup'/'guisettings.xml')
opts={'locale.audiolanguage':'English','videoplayer.preferdefaultflag':'false','locale.subtitlelanguage':'Chinese','lookandfeel.font':'Arial',
      'subtitles.fontname':'arial.ttf','subtitles.downloadfirst':'false','filelists.allowfiledeletion':'false','filelists.showextensions':'false',
      'filelists.showaddsourcebuttons':'false','filelists.showparentdiritems':'false','services.webserver':'false','services.esenabled':'false',
      'services.zeroconf':'false','services.upnp':'false','general.addonupdates':'2','general.addonnotifications':'false',
      'lookandfeel.enablerssfeeds':'false','videolibrary.updateonstartup':'false','myvideos.extractthumb':'true'}
for name,v in opts.items():
    e=gui.find("setting[@id='"+name+"']")
    if e is None: raise SystemExit('Unsupported key: '+name)
    e.attrib.pop('default',None);e.text=v
gui.find('defaultvideosettings/showsubtitles').text='false'
gui.write(out/'guisettings.xml',encoding='utf-8',xml_declaration=True)
sources=ET.Element('sources')
section=ET.SubElement(sources,'video')
favs=ET.Element('favourites')
for name in ('English Learning','Documentaries','Family Movies'):
    parent=ET.SubElement(section,'source')
    ET.SubElement(parent,'name').text=name
    path='special://profile/playlists/video/'+name.split()[0]+'/'
    ET.SubElement(parent,'path',pathversion='1').text=path
    ET.SubElement(parent,'allowsharing').text='false'
    ET.SubElement(favs,'favourite',name=name).text='ActivateWindow(Videos,"'+path+'",return)'
for name,tree in [('sources',sources),('favourites',favs)]:
    ET.ElementTree(tree).write(out/(name+'.xml'),encoding='utf-8',xml_declaration=True)
print('Indexed',len(approved),'videos in',len(dirs),'groups. No USB writes.')
