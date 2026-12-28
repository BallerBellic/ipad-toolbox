"""Generate an AltStore-style catalog without executing app code."""
import os, json, fnmatch, re, plistlib, zipfile, hashlib, tempfile, shutil, sys
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import quote
from datetime import date

def request(url):
    headers={'User-Agent':'iPad16-Catalog/1'}
    if url.startswith('https://api.github.com/') and os.getenv('GH_TOKEN'):
        headers['Authorization']='Bearer '+os.environ['GH_TOKEN']
    return urlopen(Request(url,headers=headers),timeout=90)

def candidates(repo,pattern,items):
    for release in sorted(items,key=lambda r:r.get('published_at') or '',reverse=True):
        if release['draft'] or (release['prerelease'] and not repo.startswith('CoreyHayward/')):
            continue
        assets=[a for a in release['assets'] if fnmatch.fnmatchcase(a['name'],pattern)]
        if len(assets)!=1: continue
        a=assets[0]
        if not a['browser_download_url'].lower().startswith('https://github.com/'+repo.lower()+'/releases/download/'): continue
        yield release['tag_name'],a['browser_download_url'],a['updated_at'][:10],a['size'],a.get('digest')

def inspect_ipa(f):
    with zipfile.ZipFile(f) as z:
        plist,=[x for x in z.infolist() if re.fullmatch(r'Payload/[^/]+\.app/Info\.plist',x.filename)]
        if plist.file_size>4000000: raise ValueError('plist too large')
        d=plistlib.loads(z.read(plist))
        if 'DTPlatformName' in d and d['DTPlatformName']!='iphoneos': raise ValueError('platform')
        return d['CFBundleIdentifier'], d.get('MinimumOSVersion'), d.get('CFBundleShortVersionString')

def download(url,size,digest):
    h=hashlib.sha256()
    with tempfile.TemporaryFile() as f, request(url) as r:
        if not r.url.startswith('https://'): raise ValueError('HTTPS required')
        for chunk in iter(lambda:r.read(262144),b''):
            if f.tell()+len(chunk)>600000000: raise ValueError('oversize')
            h.update(chunk); f.write(chunk)
        n=f.tell()
        if size and size!=n: raise ValueError('size mismatch')
        if digest and digest.startswith('sha256:') and digest!='sha256:'+h.hexdigest(): raise ValueError('digest mismatch')
        bundle,minimum,short=inspect_ipa(f)
        return bundle,minimum,short,n,h.hexdigest()

def entry(name,repo,desc,bundle,tag,url,day,size,minimum=None,sha=None):
    v=dict(version=tag.removeprefix('ios-').lstrip('v'),date=day,size=size,downloadURL=url,localizedDescription=desc)
    if minimum: v['minOSVersion']=minimum
    version=dict(v)
    if sha: version['sha256']=sha
    author=repo.split('/')[0]
    icon='https://github.com/'+(author if '/' in repo else 'TheResonanceTeam')+'.png?size=180'
    return dict(name=name,bundleIdentifier=bundle,developerName=author,iconURL=icon,
                screenshotURLs=[],screenshots=[],versions=[version],versionDate=day,
                versionDescription=desc,**v)

def supported(value):
    return not value or tuple((list(map(int,value.split('.')))+[0,0])[:3]) <= (16,2,0)

PLAYCOVER_EXCLUDE = {'Filza File Manager', 'Feather', 'TrollApps'}

def playcover_entries(apps, bundle_versions=None):
    versions = bundle_versions or {}
    return [
        dict(
            bundleID=a['bundleIdentifier'],
            name=a['name'],
            version=versions.get(a['downloadURL']) or re.sub(r'-build\d+$', '', a['version']),
            itunesLookup='',
            link=a['downloadURL'],
        )
        for a in apps
        if a.get('downloadURL', '').lower().endswith('.ipa') and a.get('name') not in PLAYCOVER_EXCLUDE
    ]

def main(seed=False):
    target=Path('source.json')
    pc_target=Path('playcover.json')
    old={a['name']:a for a in json.loads(target.read_text())['apps']} if target.exists() else {}
    bundle_versions={a['link']:a['version'] for a in json.loads(pc_target.read_text())} if pc_target.exists() else {}
    result=[]; warnings=[]
    for row in Path('apps.psv').read_text().splitlines():
        name,repo,pattern,tag,file,day,mb,bundle,desc=row.split('|')
        manual='/' not in repo
        url=('https://tigisoftware.com/download/' if manual else 'https://github.com/'+repo+'/releases/download/'+tag+'/')+file
        item=entry(name,repo,desc,bundle,tag,url,day,round(float(mb)*1048576))
        if seed:
            result.append(item); continue
        prior=old.get(name)
        try:
            if manual:
                choices=[(tag,url,day,0,None)]
            else:
                with request('https://api.github.com/repos/'+repo+'/releases?per_page=50') as response:
                    choices=candidates(repo,pattern,json.load(response))
            for t,u,d,n,digest in choices:
                if prior and prior['downloadURL']==u and prior['versions'][0].get('sha256') and (manual or (prior['size']==n and prior['versionDate']==d and (not digest or digest=='sha256:'+prior['versions'][0]['sha256']))):
                    result.append(prior); break
                ident,minimum,short,size,sha=download(u,n,digest)
                if not supported(minimum):
                    print(name,t,'requires',minimum); continue
                if prior and prior['versions'][0].get('sha256') and prior['bundleIdentifier']!=ident:
                    raise ValueError('bundle ID changed')
                if short: bundle_versions[u]=short
                result.append(entry(name,repo,desc,ident,t,u,d,size,minimum,sha)); break
            else: raise ValueError('no matching release for iPadOS 16.2')
        except Exception as error:
            warnings.append(name)
            print('::warning::',name,str(error)[:150])
            if prior and prior['versions'][0].get('sha256'): result.append(prior)
    if not result or len({a['bundleIdentifier'] for a in result})!=len(result): raise RuntimeError('Empty catalog or duplicate IDs')
    if not seed and len(warnings)==len(result)==len(old): raise RuntimeError('Sources unavailable')
    obj=dict(name='iPad 16 • Toolbox',identifier='org.ipad16.toolbox',subtitle='Streaming und Werkzeuge für TrollStore',
        description='Originalquellen der Projekte. Für iPadOS 16.2 zusammengestellt.',iconURL='https://github.com/TheResonanceTeam.png?size=180',tintColor='166D78',apps=result,news=[])
    # External destinations belong in news, never in the installable IPA list.
    links = [
        ("jellyfin", "Jellyfin Mobile", "iPad-App für den eigenen Jellyfin-Server. Im App Store ab iPadOS 12.4.", "https://apps.apple.com/de/app/jellyfin-mobile/id1480192618"),
        ("vidhub", "VidHub", "Videoplayer für lokale Dateien, NAS und Medienserver. Im App Store ab iPadOS 16.0.", "https://apps.apple.com/de/app/vidhub/id6761185000"),
        ("dispatcharr", "Dispatcharr", "IPTV und EPG zentral verwalten. Auf einem Server installieren und über den Browser bedienen.", "https://github.com/Dispatcharr/Dispatcharr#readme"),
    ]
    obj['website'] = 'https://github.com/BallerBellic/ipad-toolbox#medien'
    obj['news'] = [dict(title=title, identifier='media.'+key, caption=caption,
                        date='2026-12-27', tintColor='166D78', url=url, notify=False)
                   for key, title, caption, url in links]
    tmp=target.with_suffix('.tmp')
    tmp.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    tmp.replace(target)
    pc_tmp=pc_target.with_suffix('.tmp')
    pc_tmp.write_text(json.dumps(playcover_entries(result, bundle_versions),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    pc_tmp.replace(pc_target)
    print(len(result),'apps;',len(warnings),'warnings')
if __name__=='__main__': main('--seed' in sys.argv)
