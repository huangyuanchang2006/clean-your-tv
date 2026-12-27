"""Approve the Quick Connect code on the selected family TV as English, never as Parent."""
import re, subprocess, sys, xml.etree.ElementTree as ET
from media import Session, VIEWER
if len(sys.argv)!=2: raise SystemExit('Pass the ADB serial of the television.')
def read(*args):
    return subprocess.check_output(['adb','-s',sys.argv[1],'exec-out',*args],timeout=15).decode()
if read('getprop','ro.product.device').strip()!='mulan': raise SystemExit('Wrong device')
s=read('uiautomator','dump','/dev/tty')
ui=ET.fromstring(s[:s.rindex('</hierarchy>')+12])
def field(name):
    values=[e.get('text','') for e in ui.iter('node') if e.get('resource-id')=='org.jellyfin.androidtv:id/'+name and e.get('package')=='org.jellyfin.androidtv']
    if len(values)!=1: raise SystemExit('Open the Quick Connect screen on this TV.')
    return values[0]
if 'CleanYourTV' not in field('subtitle'): raise SystemExit('Unexpected server')
code=re.sub(r'\s','',field('quick_connect_code'))
if not re.fullmatch('[0-9]{6}',code): raise SystemExit('Invalid pairing screen')
with Session(VIEWER) as s:
    u=s.get('/Users/Me')
    if u['Name']!=VIEWER or u['Policy']['IsAdministrator']: raise SystemExit('Unexpected account')
    try: ok=s.post('/QuickConnect/Authorize',code=code)
    except Exception: raise SystemExit('Authorization failed, check the current code on the TV.') from None
    if not ok: raise SystemExit('Code not accepted')
    print('Jellyfin accepted pairing for English.')
