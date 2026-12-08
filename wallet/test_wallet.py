import json
from pathlib import Path
import tempfile
import unittest
from wallet_core import PublicStore,CHARSET,balances,endpoint,segq_assets,sync_address,validate_address

def encode(program):
    values=[0];acc=bits=0
    for byte in program:
        acc=(acc<<8)|byte;bits+=8
        while bits>=5:bits-=5;values.append((acc>>bits)&31)
    if bits:values.append((acc<<(5-bits))&31)
    check=1
    for value in [3,3,0,2,3]+values+[0]*6:
        top=check>>25;check=((check&0x1ffffff)<<5)^value
        for bit,generator in enumerate([0x3b6a57b2,0x26508e6d,0x1ea119fa,0x3d4233dd,0x2a1462b3]):
            if top>>bit&1:check^=generator
    check^=1
    return 'bc1'+''.join(CHARSET[v] for v in values+[(check>>(5*(5-i)))&31 for i in range(6)])

ADDRESS=encode(bytes(range(32)))
OTHER=encode(bytes([7])*32)
INSCRIPTION='a'*64+'i0'
TXID='b'*64

class WalletTests(unittest.TestCase):
    def test_bip173_published_p2wsh_vector(self):
        self.assertEqual(validate_address('bc1qrp33g0q5c5txsp9arysrx4k6zdkfs4nce4xj0gdcccefvpysxf3qccfmv3'),
                         'bc1qrp33g0q5c5txsp9arysrx4k6zdkfs4nce4xj0gdcccefvpysxf3qccfmv3')
    def test_reject_address_mutation_and_wrong_type(self):
        for bad in [ADDRESS[:-1]+('q' if ADDRESS[-1]!='q' else 'p'),ADDRESS.upper(),'bc1p'+'a'*58,'1'+ADDRESS[1:],None,True]:
            with self.assertRaises(ValueError):validate_address(bad)
    def test_balance_validation(self):
        data={'chain_stats':{'funded_txo_sum':100,'spent_txo_sum':20},'mempool_stats':{'funded_txo_sum':5,'spent_txo_sum':10}}
        self.assertEqual(balances(data),{'confirmed':80,'pending':-5})
        data['chain_stats']['funded_txo_sum']=True
        with self.assertRaises(ValueError):balances(data)
    def asset(self,records=None,info=None,output=None):
        return segq_assets(records or [{'id':1,'inscription':INSCRIPTION}], [INSCRIPTION],ADDRESS,
            lambda _:info or {'address':ADDRESS,'satpoint':TXID+':0:0'},
            lambda *_:output or {'address':ADDRESS,'spent':False,'confirmed':True,'value':10000})
    def test_asset_requires_current_unspent_confirmed_ownership(self):
        self.assertEqual(self.asset()[0]['edition'],1)
        self.assertEqual(self.asset(info={'address':OTHER,'satpoint':TXID+':0:0'}),[])
        self.assertEqual(self.asset(output={'address':ADDRESS,'spent':True,'confirmed':True,'value':10000}),[])
        self.assertEqual(self.asset(output={'address':ADDRESS,'spent':False,'confirmed':False,'value':10000}),[])
    def test_presale_not_claimed_as_owned(self):
        self.assertEqual(self.asset(records=[{'id':1,'state':'reserved','inscription':None}]),[])
    def test_conflicting_registry_fails_closed(self):
        with self.assertRaises(ValueError):self.asset(records=[{'id':1,'inscription':INSCRIPTION},{'id':2,'inscription':INSCRIPTION}])
    def test_public_store_never_preserves_private_fields_or_trust_claims(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'wallet.json'
            path.write_text(json.dumps({'format':'segq-public-wallet-v1','accounts':[{'address':ADDRESS,'label':'Vault','secret':'fixture-secret','verified':True}]}))
            store=PublicStore(path);store.save();data=path.read_text()
            self.assertNotIn('fixture-secret',data);self.assertNotIn('verified',data)
            with self.assertRaises(ValueError):store.add(ADDRESS,'Duplicate')
            self.assertEqual(len(store.accounts),1)
    def test_bad_file_not_overwritten(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'wallet.json';path.write_text('broken')
            with self.assertRaises(ValueError):PublicStore(path)
            self.assertEqual(path.read_text(),'broken')
    def test_remote_plaintext_and_credentials_rejected(self):
        self.assertEqual(endpoint('http://127.0.0.1:8080/'),'http://127.0.0.1:8080')
        for value in ['http://example.com','https://user:secret@example.com','file:///etc/passwd','https://example.com/?token=secret']:
            with self.assertRaises(ValueError):endpoint(value)
    def test_indexer_failure_is_unknown_not_zero(self):
        def reader(url):
            if url.endswith('/address/'+ADDRESS):return {'chain_stats':{'funded_txo_sum':10,'spent_txo_sum':0},'mempool_stats':{'funded_txo_sum':0,'spent_txo_sum':0}}
            raise OSError('offline')
        result=sync_address(ADDRESS,'http://127.0.0.1:8080',reader)
        self.assertEqual(result['balance']['confirmed'],10)
        self.assertIsNone(result['assets']);self.assertIsNotNone(result['asset_error'])
    def test_network_reads_only_receive_public_addresses(self):
        calls=[]
        def reader(url):
            calls.append(url)
            if url.endswith('/txs'):return []
            if url.endswith('/editions'):return {'records':[]}
            if url.startswith('http://127.0.0.1:8080'):return {'inscriptions':[]}
            return {'chain_stats':{'funded_txo_sum':0,'spent_txo_sum':0},'mempool_stats':{'funded_txo_sum':0,'spent_txo_sum':0}}
        result=sync_address(ADDRESS,'http://127.0.0.1:8080',reader)
        self.assertEqual(result['assets'],[])
        self.assertEqual(result['history'],[])
        self.assertEqual(len(calls),4)

if __name__=='__main__':unittest.main()
