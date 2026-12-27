import os
import sys
import time
import xbmc
import xbmcgui
import xbmcplugin
import xbmcvfs
from catalog import volumes,scan,read,write,key,image_url

handle=int(sys.argv[1])
base=xbmcvfs.translatePath('special://profile/cyt_wall/')
state=os.path.join(base,'history.json')
home=xbmcgui.Window(10000)
home.setProperty('CYT.Loading',str(time.time()))
try:
    before=read(state)
    rows,after=scan(volumes(),before)
    if before!=after: write(state,after)
    links=read(os.path.join(base,'legacy.json'))
    existing=read(os.path.join(base,'cached.json'))
    items=[]
    keys=[]
    xbmcplugin.setContent(handle,'videos')
    xbmcplugin.setPluginCategory(handle,'USB 电影库')
    xbmcplugin.addSortMethod(handle,xbmcplugin.SORT_METHOD_UNSORTED)
    for label,path,version in rows:
        uid=key(path)
        target=links.get(uid,path) if not version else path
        thumb=existing.get(uid) if not version else None
        li=xbmcgui.ListItem(label=label,path=target,offscreen=True)
        li.addContextMenuItems([('搜索片名 / 清除筛选', 'SendClick(19)')])
        li.setProperty('IsPlayable','true')
        li.setArt({'thumb':thumb or image_url(path,version)})
        li.getVideoInfoTag().setTitle(label)
        items.append((target,li,False))
        keys.append(uid)
    if not rows:
        xbmcgui.Dialog().notification('USB 电影库','请插入装有视频的 U 盘',time=2800,sound=False)
    xbmcplugin.addDirectoryItems(handle,items,len(items))
    position=read(os.path.join(base,'position.json')).get('key')
    selected=keys.index(position) if position in keys else 0
    write(os.path.join(base,'current.json'),{'keys':keys,'selected':selected})
    home.setProperty('CYT.Rows',str(len(items)))
    xbmcplugin.endOfDirectory(handle,succeeded=True,cacheToDisc=False)
    home.setProperty('CYT.Ready',str(time.time()))
    xbmc.log('CYT wall rows='+str(len(items))+' restore='+str(selected),xbmc.LOGINFO)
finally:
    home.clearProperty('CYT.Loading')
