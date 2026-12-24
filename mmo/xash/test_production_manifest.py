import json
import tempfile
import unittest
from pathlib import Path
from production_manifest import inventory, digest, NAME

class ManifestTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.root=Path(self.temp.name)
        self.addCleanup(self.temp.cleanup)
        self.model=self.root/'xash/avatars/test.mdl'
        self.model.parent.mkdir(parents=True)
        self.model.write_bytes(b'IDST-example')
        self.manifest=self.model.parent/'manifest.json'
        self.manifest.write_text(json.dumps([{'file':'test.mdl','sha':digest(self.model)}]))
    def create(self):
        return inventory(self.root,'a'*40,required=())
    def test_deterministic_and_asset_hashes(self):
        m=self.create()
        self.assertEqual(m['declaredAssetHashesVerified'],1)
        self.assertEqual(m,self.create())
        (self.root/NAME).write_text('not included')
        self.assertEqual(m,self.create())
    def test_changed_model_fails(self):
        self.model.write_bytes(b'tampered')
        with self.assertRaisesRegex(ValueError,'manifest mismatch'):
            self.create()
    def test_no_archive_or_symlink(self):
        p=self.root/'demo.zip';p.write_bytes(b'unsafe')
        with self.assertRaisesRegex(ValueError,'Unapproved archive'):
            self.create()
        p.unlink()
        (self.root/'link').symlink_to(self.model)
        with self.assertRaisesRegex(ValueError,'Symlink forbidden'):
            self.create()
    def test_lore_provenance_validates_original_packaged_bytes(self):
        source=self.root/'xash/art/art_25.mdl'
        source.parent.mkdir(parents=True)
        source.write_bytes(b'original-art')
        derived=self.root/'xash/shift/lore/hive_aquila_large.mdl'
        derived.parent.mkdir(parents=True)
        derived.write_bytes(source.read_bytes())
        (derived.parent/'manifest.json').write_text(json.dumps({'entries':[{
            'file':derived.name,'sha256':digest(derived),'source':{
                'kind':'original-native-art','file':source.name,'sha256':digest(source)}}]}))
        self.assertEqual(self.create()['declaredAssetHashesVerified'],3)
        source.write_bytes(b'altered-art')
        with self.assertRaisesRegex(ValueError,'xash/art/art_25.mdl'):
            self.create()
    def test_declared_traversal_fails(self):
        self.manifest.write_text(json.dumps([{'file':'../test.mdl','sha':digest(self.model)}]))
        with self.assertRaisesRegex(ValueError,'Invalid asset path'):
            self.create()

if __name__=='__main__':
    unittest.main()
