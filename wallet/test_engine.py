import json
from pathlib import Path
import shutil
import tempfile
import unittest
import pqsb_local

class PqsbIntegrationTests(unittest.TestCase):
    def test_real_level80_vault_restore_tamper_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as directory:
            first=Path(directory)/'private.json'
            second=Path(directory)/'backup.json'
            address=pqsb_local.operate('new',first)
            shutil.copy2(first,second)
            self.assertEqual(address,pqsb_local.operate('restore',second))
            original=first.read_bytes()
            with self.assertRaises(FileExistsError):pqsb_local.operate('new',first)
            self.assertEqual(first.read_bytes(),original)
            data=json.loads(original)
            for key,value in [('network','regtest'),('spent_by','a'*64),('pins',1),('script','00'*1985),('scalars',[])]:
                changed=dict(data);changed[key]=value;second.write_text(json.dumps(changed))
                with self.assertRaises(ValueError):pqsb_local.operate('restore',second)
    def test_two_vaults_are_independent(self):
        with tempfile.TemporaryDirectory() as directory:
            first=pqsb_local.operate('new',Path(directory)/'one.json')
            second=pqsb_local.operate('new',Path(directory)/'two.json')
            self.assertNotEqual(first,second)
    def test_integrity_manifest_is_pinned(self):
        pqsb_local.verify_engine()
        self.assertEqual(len(pqsb_local.MANIFEST_SHA256),64)

if __name__=='__main__':unittest.main()
