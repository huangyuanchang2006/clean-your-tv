"""Only aggregate statistics, no file names or volume IDs are logged."""
import subprocess, sys, re, collections, os
def inspect(serial):
    def read(cmd):
        return subprocess.check_output(['adb','-s',serial,'exec-out',cmd],timeout=45,stderr=subprocess.DEVNULL)
    if read("getprop ro.product.device").strip()!=b'mulan':raise SystemExit('Unexpected device')
    ids=[a.split()[2] for a in read('sm list-volumes public').decode().splitlines() if len(a.split())==3 and a.split()[1]=='mounted' and re.fullmatch('[0-9a-fA-F-]+',a.split()[2])]
    print('Mounted portable volumes:',len(ids))
    for vol in ids:
        base='/storage/'+vol
        info=read('df -k '+base+' | tail -1').decode().split()
        if len(info)>4:print('Capacity / free GiB:',round(int(info[-5])/1048576,1),round(int(info[-3])/1048576,1))
        files=read("find "+base+" -type f -print0 2>/dev/null").decode('utf8','replace').split('\0')
        allfiles=[p[len(base)+1:] for p in files if p.startswith(base+'/')]
        print('Total files:',len(allfiles))
        videos=set('mp4 mkv avi ts m4v webm mov m2ts mpg mpeg flv wmv rmvb vob 3gp asf mts'.split())
        other=set('srt ass ssa vtt sub idx nfo png jpg jpeg webp'.split())
        exts=collections.Counter()
        groups=collections.Counter()
        for p in allfiles:
            ext=p.rsplit('.',1)[-1].lower()
            if ext in videos|other and not p.rsplit('/',1)[-1].startswith('.'):
                exts[ext]+=1
                if ext in videos:
                    groups[p.partition('/')[0] if '/' in p else 'ROOT']+=1
        print('Recognized video count:',sum(groups.values()),'Related extensions:',dict(exts))
        print('Video counts per top-level group:',sorted(groups.values(),reverse=True)[:30])
        print('Standard category paths:',[k for k in ['英语学习','英语纪录片','动画','纪录片','已审核','英语媒体库','English','Movies','Family','Kids'] if k in groups])
if __name__=='__main__': inspect(sys.argv[1])
