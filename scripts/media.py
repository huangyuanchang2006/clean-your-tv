"""Local administration of the dedicated English TV library. Never log tokens."""
import json, os, secrets, sys, time, urllib.request, urllib.parse, urllib.error
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
STATE = ROOT/'.local/jellyfin'
CRED = STATE/'accounts.json'
LIB = ROOT/'英语媒体库'/'已审核'
ADMIN, VIEWER = 'Parent', 'English'
NAME = 'English Library'
BASE = 'http://127.0.0.1:8096'
os.umask(0o077)
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None
opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect)
class Session:
    def __init__(self, user=''):
        self.user=user
        self.header = f'MediaBrowser Client="CleanYourTV", Device="Mac", DeviceId="cyt-mac-{user}", Version="1.0"'
        if user:
            ac=json.loads(CRED.read_text())
            if self.get('/System/Info/Public')['Id'] != ac['server']:
                raise RuntimeError('Unexpected Jellyfin instance')
            a=self.post('/Users/AuthenticateByName',{'Username':user,'Pw':ac[user]})
            self.uid=a['User']['Id']
            self.header+=', Token="'+a['AccessToken']+'"'
    def call(self,path,data=None,**query):
        req=urllib.request.Request(BASE+path+('?' + urllib.parse.urlencode(query,doseq=True) if query else ''),
            data=None if data is None else json.dumps(data).encode(),
            headers={'Authorization':self.header,'Content-Type':'application/json','Accept':'application/json'})
        try:
            with opener.open(req,timeout=18) as resp:
                b=resp.read()
                return json.loads(b) if b else None
        except urllib.error.HTTPError as exc:
            print('Jellyfin',path.split('/')[1:2],exc.code,file=sys.stderr)
            raise
    def get(self,path,**query): return self.call(path,**query)
    def post(self,path,body=None,**query): return self.call(path,body if body is not None else {},**query)
    def __enter__(self): return self
    def __exit__(self,*args):
        if self.user: self.post('/Sessions/Logout')
def bootstrap():
    import subprocess
    check=subprocess.check_output(['lsof','-nP','-iTCP:8096','-sTCP:LISTEN'],text=True).splitlines()[1:]
    if len(check)!=1 or '127.0.0.1:8096' not in check[0] or 'jellyfin' not in check[0]:
        raise RuntimeError('Setup requires a loopback-only listener')
    s=Session()
    info=s.get('/System/Info/Public')
    if not info['StartupWizardCompleted']:
        if not CRED.exists():
            with CRED.open('x') as f:
                json.dump({'server':info['Id'],ADMIN:secrets.token_urlsafe(24),VIEWER:secrets.token_urlsafe(18)},f,indent=2)
        ac=json.loads(CRED.read_text())
        if info['Id']!=ac['server']: raise RuntimeError('Check server identity')
        s.post('/Startup/Configuration',dict(ServerName='CleanYourTV',UICulture='zh-CN',PreferredMetadataLanguage='en',MetadataCountryCode='US'))
        u=s.get('/Startup/User')
        if u['Name']!=ADMIN:
            s.post('/Startup/User',dict(Name=ADMIN,Password=ac[ADMIN]))
        s.post('/Startup/RemoteAccess',dict(EnableRemoteAccess=False))
        s.post('/Startup/Complete')
    if not LIB.is_dir() or LIB.is_symlink() or any(x.is_symlink() for x in LIB.rglob('*')):
        raise RuntimeError('Unexpected library path')
    with Session(ADMIN) as a:
        cfg=a.get('/System/Configuration')
        cfg.update(EnableExternalContentInSuggestions=False,QuickConnectAvailable=True,ServerName='CleanYourTV')
        a.post('/System/Configuration',cfg)
        folders=a.get('/Library/VirtualFolders')
        if not folders:
            opts=dict(Enabled=True,PathInfos=[{'Path':str(LIB)}],EnableInternetProviders=False,EnableRealtimeMonitor=True,EnablePhotos=False,
                      SaveLocalMetadata=False,EnableTrickplayImageExtraction=False,EnableChapterImageExtraction=False,SubtitleDownloadLanguages=[],
                      PreferredMetadataLanguage='en',AllowEmbeddedSubtitles='AllowAll')
            a.post('/Library/VirtualFolders',{'LibraryOptions':opts},name=NAME,collectionType='homevideos',refreshLibrary='true')
            time.sleep(2)
        fid=library(a)['ItemId']
        users=a.get('/Users')
        if VIEWER not in {u['Name'] for u in users}:
            a.post('/Users/New',{'Name':VIEWER,'Password':json.loads(CRED.read_text())[VIEWER]})
        v=next(u for u in a.get('/Users') if u['Name']==VIEWER)
        if v['Policy']['IsAdministrator']: raise RuntimeError('Expected an unprivileged user')
        p=v['Policy'].copy()
        for key in ('EnableCollectionManagement','EnableSubtitleManagement','EnableLyricManagement','EnableUserPreferenceAccess',
                    'EnableRemoteControlOfOtherUsers','EnableSharedDeviceControl','EnableRemoteAccess','EnableLiveTvManagement',
                    'EnableLiveTvAccess','EnableContentDeletion','EnableContentDownloading','EnableSyncTranscoding','EnableMediaConversion',
                    'EnableAllChannels','EnableAllFolders','EnablePublicSharing'):
            p[key]=False
        p.update(EnabledFolders=[fid],EnabledChannels=[],EnableContentDeletionFromFolders=[],EnableMediaPlayback=True,SyncPlayAccess='None')
        a.post('/Users/'+v['Id']+'/Policy',p)
        c=v['Configuration'].copy()
        c.update(AudioLanguagePreference='eng',PlayDefaultAudioTrack=False,RememberAudioSelections=False,
                 SubtitleLanguagePreference='zho',SubtitleMode='None',RememberSubtitleSelections=False,
                 EnableNextEpisodeAutoPlay=False,DisplayMissingEpisodes=False)
        a.post('/Users/Configuration',c,userId=v['Id'])
        parent=a.get('/Users/Me')
        pol=parent['Policy'].copy()
        pol.update(IsHidden=True,EnableRemoteAccess=False)
        a.post('/Users/'+a.uid+'/Policy',pol)
def library(a):
    folders=a.get('/Library/VirtualFolders')
    if len(folders)!=1 or folders[0]['Locations']!=[str(LIB)] or folders[0]['Name']!=NAME:
        raise RuntimeError('Unexpected library scope')
    return folders[0]
def verify():
    with Session(ADMIN) as a:
        f=library(a)
        assert not f['LibraryOptions']['EnableInternetProviders']
        assert a.get('/Users/Me')['Policy']['IsHidden']
        assert not a.get('/System/Configuration')['EnableExternalContentInSuggestions']
        print('Library scope OK; internet providers and external suggestions off.')
    with Session(VIEWER) as s:
        v=s.get('/Users/Me')
        p,c=v['Policy'],v['Configuration']
        assert not any(p[k] for k in ['IsAdministrator','EnableContentDeletion','EnableContentDownloading','EnableAllFolders','EnableLiveTvAccess','EnableRemoteAccess','EnablePublicSharing','EnableUserPreferenceAccess'])
        assert p['EnableMediaPlayback'] and p['EnabledFolders']==[f['ItemId']]
        assert c['AudioLanguagePreference']=='eng' and not c['PlayDefaultAudioTrack'] and not c['RememberAudioSelections']
        assert c['SubtitleLanguagePreference']=='zho' and c['SubtitleMode']=='None' and not c['RememberSubtitleSelections']
        print('Viewer permissions OK; English priority, Chinese subtitles initially off.')
        views=s.get('/UserViews')['Items']
        print('Views:',[i['Name'] for i in views])
        assert [i['Name'] for i in views]==[NAME]
        n=s.get('/Items',recursive='true',includeItemTypes='Movie,Video,Episode',limit=1)['TotalRecordCount']
        print('Visible videos:',n)
if __name__=='__main__':
    if sys.argv[1:]==['init']: bootstrap()
    elif sys.argv[1:]: raise SystemExit('Use init or no arguments to verify')
    verify()
