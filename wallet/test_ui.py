import runpy
import tempfile
from pathlib import Path
import tkinter as tk
import unittest

class WalletUiTests(unittest.TestCase):
    def test_six_languages_and_all_pages_without_network_or_private_data(self):
        app=runpy.run_path(str(Path(__file__).with_name('wallet.pyw')))
        with tempfile.TemporaryDirectory() as directory:
            root=tk.Tk();root.withdraw()
            wallet=app['Wallet'](root,Path(directory)/'public.json')
            try:
                for code,_ in app['locales'].LANGUAGES:
                    wallet.locale=code
                    for page in ['Overview','Assets','Vaults','Activity','Settings']:
                        wallet.navigate(page);root.update_idletasks()
                        self.assertEqual(wallet.page,page)
                        self.assertFalse(wallet.online)
                        self.assertFalse(wallet.busy)
                self.assertEqual(wallet.cache,{})
                self.assertFalse((Path(directory)/'public.json').exists())
            finally:root.destroy()

if __name__=='__main__':unittest.main()
