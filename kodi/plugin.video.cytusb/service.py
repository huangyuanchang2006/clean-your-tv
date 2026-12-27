"""Route Kodi's Android Videos intent and refresh on local storage changes."""
import os
import time
import traceback
import xbmc
import xbmcgui
import xbmcvfs
from catalog import read, write, volumes

WALL='plugin://plugin.video.cytusb/'
BASE=xbmcvfs.translatePath('special://profile/cyt_wall/')
POSITION=os.path.join(BASE,'position.json')
ENTRY='special://profile/playlists/video/USB/'
ENTRY_PATHS={ENTRY,xbmcvfs.translatePath(ENTRY)}
monitor=xbmc.Monitor()
from episode_kodi import EpisodePlayer
player=EpisodePlayer()
home=xbmcgui.Window(10000)
home.clearProperty('CYT.Loading')
home.clearProperty('CYT.Ready')
log=lambda s:xbmc.log('CYT '+s,xbmc.LOGINFO)
builtin=xbmc.executebuiltin
get=xbmc.getInfoLabel
last_volume=None
ready=''
keys=[]
selection=None
last_saved=read(POSITION).get('key')
pending_at=0
startup=True
retry_at=0
check_at=0
refresh_at=0
last_route=''
restoring=False
filtered=False
tries=0
log('service ready')
while not monitor.waitForAbort(0.20):
    try:
        player.update_episode(home)
        now=time.monotonic()
        if player.isPlaying():
            startup=False
            monitor.waitForAbort(.8)
            continue
        window=xbmcgui.getCurrentWindowId()
        folder=get('Container.FolderPath') if window==10025 else ''
        folder=folder.rstrip('/')+'/' if folder else ''
        wall=folder==WALL
        entering=folder in ENTRY_PATHS
        if now>=check_at:
            check_at=now+1.5
            current=volumes()
            if last_volume is not None and current!=last_volume:
                refresh_at=now+1.2
                log('mount change count='+str(len(current)))
            last_volume=current
        if startup and window in (10000,10025):
            startup=False
            if window==10000 and not home.getProperty('CYT.Loading'):
                builtin('ActivateWindow(Videos,'+WALL+',return)')
                log('startup route')
                retry_at=now+.7
                continue
        route='wall' if wall else 'entry' if entering else str(window)
        if route!=last_route:
            log('window='+route)
            last_route=route
        if entering and now>=retry_at and not home.getProperty('CYT.Loading'):
            retry_at=now+3
            builtin('Container.Update('+WALL+',replace)')
            continue
        if not wall or home.getProperty('CYT.Loading'): continue
        if refresh_at and now>=refresh_at:
            refresh_at=0
            builtin('Container.Refresh')
            continue
        fresh=home.getProperty('CYT.Ready')
        if fresh and fresh!=ready:
            ready=fresh
            data=read(os.path.join(BASE,'current.json'))
            keys=data.get('keys',[])
            selection=data.get('selected',0)
            restoring=True
            tries=0
            pending_at=now+.25
            builtin('Container.SetViewMode(500)')
            continue
        if not keys or now<pending_at: continue
        # Kodi filters its own view. Never use a filtered row as an index into
        # the complete catalog. Keep the original focus until the filter clears.
        if xbmc.getCondVisibility('Container.Filtered') or get('Container.NumItems') != str(len(keys)):
            filtered=True
            continue
        if filtered:
            filtered=False
            restoring=True
            tries=0
            selection=keys.index(last_saved) if last_saved in keys else 0

        if restoring:
            tries+=1
            if not xbmc.getCondVisibility('Control.IsVisible(500)') and tries<5:
                builtin('Container.SetViewMode(500)')
                pending_at=now+.3
                continue
            if selection is not None: builtin('SetFocus(500,'+str(selection)+',absolute)')
            restoring=False
            pending_at=now+.55
            log('view='+get('Container.Viewmode')+' rows='+get('Container.NumItems'))
            continue
        if not xbmc.getCondVisibility('Control.HasFocus(500)'): continue
        pos=int(get('Container(500).CurrentItem') or '0')-1
        if 0<=pos<len(keys) and keys[pos]!=last_saved:
            if selection!=pos:
                selection=pos
                pending_at=now+.25
            else:
                last_saved=keys[pos]
                write(POSITION,{'key':last_saved})
    except Exception as e:
        log('service error '+type(e).__name__+' line '+str(traceback.extract_tb(e.__traceback__)[-1].lineno))
        monitor.waitForAbort(2)
