import unittest, io, plistlib, zipfile, json, os, tempfile
from pathlib import Path
from unittest.mock import patch
import build

class Tests(unittest.TestCase):
    def test_selection(self):
        for row in Path('apps.psv').read_text().splitlines():
            _,repo,pattern,tag,file,day,*_=row.split('|')
            if '/' not in repo: continue
            def release(names,when):
                return dict(tag_name=tag,draft=False,prerelease=repo.startswith('CoreyHayward/'),published_at=when,
                    assets=[dict(name=n,browser_download_url='https://github.com/'+repo+'/releases/download/'+tag+'/'+n,updated_at=when,size=100) for n in names])
            wrong=['nightjar-tvos-8.1.6-arm64.ipa','YTKACE_1.3.1_YouTube_21.51.1.ipa','TrollSpeed+AppIntents16_2.0-13.tipa','app.deb']
            selected=list(build.candidates(repo,pattern,[release(wrong,'2027-01-01'),release(wrong+[file],day)]))
            self.assertEqual(len(selected),1,repo)
            self.assertTrue(selected[0][1].endswith('/'+file))
    def test_versions(self):
        self.assertTrue(build.supported('16.2')); self.assertFalse(build.supported('16.2.1'))
        self.assertFalse(build.supported('17.0'))
    def test_plist(self):
        f=io.BytesIO()
        with zipfile.ZipFile(f,'w') as archive:
            archive.writestr('Payload/App.app/Info.plist',plistlib.dumps({'CFBundleIdentifier':'test.id','MinimumOSVersion':'16.0','CFBundleShortVersionString':'1.2.3'},fmt=plistlib.FMT_BINARY))
        self.assertEqual(build.inspect_ipa(f),('test.id','16.0','1.2.3'))
    def test_playcover_entries(self):
        apps=[
            dict(name='Nuvio + IPTV',bundleIdentifier='com.nuvio.iptv.app',version='1.1.0-beta.10-build244',downloadURL='https://example.com/Nuvio.ipa'),
            dict(name='YTKACE',bundleIdentifier='com.google.ios.youtube',version='1.3.2',downloadURL='https://example.com/YTKACE.ipa'),
            dict(name='TrollSpeed',bundleIdentifier='ch.xxtou.hudapp',version='2.0',downloadURL='https://example.com/TrollSpeed.tipa'),
            dict(name='Feather',bundleIdentifier='thewonderofyou.Feather',version='2.10.1',downloadURL='https://example.com/Feather.ipa'),
        ]
        entries=build.playcover_entries(apps,{'https://example.com/YTKACE.ipa':'21.33.6'})
        self.assertEqual(entries,[
            dict(bundleID='com.nuvio.iptv.app',name='Nuvio + IPTV',version='1.1.0-beta.10',itunesLookup='',link='https://example.com/Nuvio.ipa'),
            dict(bundleID='com.google.ios.youtube',name='YTKACE',version='21.33.6',itunesLookup='',link='https://example.com/YTKACE.ipa'),
        ])
    def test_failure(self):
        cwd=os.getcwd()
        with tempfile.TemporaryDirectory() as temp:
            try:
                os.chdir(temp)
                Path('apps.psv').write_text('Demo|Demo|a.ipa|1|a.ipa|2026-01-01|1|test.id|Test')
                with patch('build.download',side_effect=OSError('offline')),self.assertRaises(RuntimeError): build.main()
                self.assertFalse(Path('source.json').exists())
                self.assertFalse(Path('playcover.json').exists())
            finally: os.chdir(cwd)
