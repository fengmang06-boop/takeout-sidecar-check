import runpy
import tempfile
import zipfile
from pathlib import Path
import unittest
api = runpy.run_path(str(Path(__file__).with_name('frametally-check.py')))
compare = api['compare']
class Groups(unittest.TestCase):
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
