import runpy
import tempfile
import zipfile
from pathlib import Path
import unittest
import subprocess
import sys
import warnings
api = runpy.run_path(str(Path(__file__).with_name('frametally-check.py')))
compare = api['compare']
class Groups(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def make(self, directory, names):
        p = self.root / directory / 'Family-private.zip'
        p.parent.mkdir(exist_ok=True)
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", message="Duplicate name:.*", category=UserWarning)
            with zipfile.ZipFile(p, 'x') as z:
                for name in names:
                    z.writestr(name, b'synthetic test data')
        return p

    def command(self, *args):
        return subprocess.run([sys.executable, '-B', str(Path(__file__).with_name('frametally-check.py')),
                               *map(str,args)], capture_output=True, text=True)

    def test_location_and_reversed_order(self):
        a = self.make('a', ['A/', 'A/Lake.JPG', 'A/Lake.JPG'])
        b = self.make('b', ['A/Lake(1).JPG', 'A/Lake.JPG.json'])
        saved = [p.read_bytes() for p in (a,b)]
        for paths,first,second in [([a,b,a],1,2),([b,a],2,1)]:
            r = self.command(*paths)
            self.assertEqual(r.returncode, 0)
            self.assertIn(f'media ZIP {first} entry 2',r.stdout)
            self.assertIn(f'media ZIP {first} entry 3',r.stdout)
            self.assertIn(f'json ZIP {second} entry 2',r.stdout)
            self.assertIn('2 ZIPs read. 1 group to review.',r.stdout)
            self.assertNotIn(str(self.root),r.stdout)
        self.assertEqual(saved, [p.read_bytes() for p in (a,b)])

    def test_summary_is_counts_only(self):
        a = self.make('secret', ['Private/Lake.jpg', 'Private/Lake-edited.jpg',
                                 'Private/Lake.jpg.json', 'Private/Other.jpg'])
        r = self.command('--counts-only',a)
        self.assertEqual(r.returncode,0)
        self.assertIn('2 media entries and 1 JSON entry.', r.stdout)
        for name in ['Lake','secret','Family-private','Other','Private',str(self.root)]:
            self.assertNotIn(name.lower(),(r.stdout+r.stderr).lower())

    def test_all_or_nothing(self):
        a = self.make('secret', ['Secret.jpg', 'Secret(1).jpg'])
        b = self.root/'Private-hidden.zip'
        for data in (None, b'not a zip', a.read_bytes()[:-18]):
            if data is not None:
                b.write_bytes(data)
            for flags in [[],['--counts-only']]:
                r = self.command(*flags,a,b)
                self.assertEqual((r.returncode,r.stdout),(2,''))
                self.assertIn('No report produced',r.stderr)
                self.assertNotIn('Private-hidden',r.stderr)
                self.assertNotIn('Secret',r.stderr)
                self.assertNotIn('Traceback',r.stderr)

    def test_empty_result_is_not_a_verdict(self):
        a = self.make('a', ['ok.jpg','ok.jpg.json'])
        self.assertIn('does not verify a backup',api['report']([a],True))
        self.assertEqual(list(api['entries']([a,a]))[0], (a.name,'ok.jpg'))

    def test_offset(self):
        media = ['IMG.JPG', 'IMG(1).JPG', 'IMG(2).JPG', 'IMG-edited.JPG']
        metadata = ['IMG.JPG.supplemental-metadata'+n+'.json' for n in ['', '(1)', '(2)', '(3)']]
        with tempfile.TemporaryDirectory() as parent:
            files = []
            for i, names in enumerate([media, metadata]):
                p=Path(parent)/f'{i}.zip'
                with zipfile.ZipFile(p,'w') as z:
                    for name in names:
                        z.writestr('Album/'+name,b'test')
                files.append(p)
            groups = list(compare(api['entries'](files)))
            self.assertEqual(len(groups),1)
            self.assertEqual(len(groups[0][1]),8)
    def test_folder_boundaries(self):
        self.assertFalse(list(compare([('a','a/i.jpg'),('a','b/i.jpg'),('b','b/i.jpg.json')])))
    def test_same_path(self):
        self.assertEqual(len(list(compare([('a','clip.mov'),('b','clip.mov')]))),1)
    def test_no_media(self):
        self.assertFalse(list(compare([('a','i.jpg.json'),('b','i.jpg.json')])))
if __name__=='__main__':unittest.main()
