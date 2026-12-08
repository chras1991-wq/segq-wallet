"""Public-only wallet state and explicit network reads. No signing or broadcast API."""
import hashlib
import json
import os
import re
import tempfile
import urllib.request
from pathlib import Path
from urllib.parse import urlsplit

REVISION = '944bc932151ea61bfd4774b6855a36a2b96b62bb'
CHARSET = 'qpzry9x8gf2tvdw0s3jn54khce6mua7l'
INSCRIPTION = re.compile(r'[a-f0-9]{64}i(?:0|[1-9][0-9]{0,9})\Z')
MAX_JSON = 4 * 1024 * 1024

def validate_address(address):
    """Accept only checksummed Bitcoin mainnet SegWit v0 P2WSH addresses.

    Address validity never implies that its hidden script is PQSB.
    """
    if not isinstance(address,str) or address != address.lower() or len(address)!=62 or not address.startswith('bc1q'):
        raise ValueError('Use a lowercase Bitcoin mainnet P2WSH address (bc1q, 62 characters).')
    try: values=[CHARSET.index(c) for c in address[3:]]
    except ValueError: raise ValueError('The Bitcoin address contains invalid characters.') from None
    expanded=[ord(c)>>5 for c in 'bc']+[0]+[ord(c)&31 for c in 'bc']
    checksum=1
    for value in expanded+values:
        top=checksum>>25
        checksum=((checksum&0x1ffffff)<<5)^value
        for bit,generator in enumerate([0x3b6a57b2,0x26508e6d,0x1ea119fa,0x3d4233dd,0x2a1462b3]):
            if top>>bit&1:checksum^=generator
    if checksum!=1:raise ValueError('Bitcoin address checksum failed. Check the entire address.')
    payload=values[1:-6]
    acc=bits=0
    program=[]
    for value in payload:
        acc=(acc<<5)|value;bits+=5
        while bits>=8:
            bits-=8;program.append((acc>>bits)&255)
    if values[0]!=0 or len(program)!=32 or bits>=5 or (acc<<(8-bits))&255:
        raise ValueError('Only 32-byte SegWit v0 P2WSH programs are supported.')
    return address

def endpoint(value):
    parsed=urlsplit(value)
    if (parsed.username or parsed.password or parsed.query or parsed.fragment or
        parsed.scheme not in ('http','https') or not parsed.hostname):
        raise ValueError('Use an HTTPS indexer URL, or local HTTP on 127.0.0.1.')
    if parsed.scheme=='http' and parsed.hostname not in ('127.0.0.1','localhost','::1'):
        raise ValueError('Remote indexers require HTTPS.')
    return value.rstrip('/')

def read_json(url):
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self,*args,**kwargs):raise ValueError('Indexer redirects are not accepted.')
    request=urllib.request.Request(url,headers={'Accept':'application/json','User-Agent':'SegQ-Wallet/0.1'})
    with urllib.request.build_opener(NoRedirect).open(request,timeout=15) as response:
        data=response.read(MAX_JSON+1)
    if len(data)>MAX_JSON:raise ValueError('Indexer response is too large.')
    return json.loads(data)

def integer(value):
    if type(value) is not int or not 0<=value<=21000000*100000000:
        raise ValueError('Invalid amount returned by the indexer.')
    return value

def balances(data):
    confirmed=data['chain_stats'];pending=data['mempool_stats']
    result={}
    for key,source in [('confirmed',confirmed),('pending',pending)]:
        result[key]=integer(source['funded_txo_sum'])-integer(source['spent_txo_sum'])
    if result['confirmed']<0 or result['confirmed']+result['pending']<0:
        raise ValueError('Inconsistent address balance.')
    return result

def segq_assets(records, holdings, address, lookup, output_lookup):
    """Match registry IDs to indexed ownership and current unspent transaction output.

    Results remain indexer-reported; this is not independent Bitcoin node validation.
    Duplicate/conflicting edition or inscription records fail closed.
    """
    validate_address(address)
    if not isinstance(records,list) or not isinstance(holdings,list):raise ValueError('Invalid asset index.')
    seen_ids=set();seen_inscriptions=set();assets=[]
    held=set(holdings)
    for record in records:
        number=record.get('id');inscription=record.get('inscription')
        if type(number) is not int or not 1<=number<=3333:continue
        if not isinstance(inscription,str) or not INSCRIPTION.fullmatch(inscription):continue
        if number in seen_ids or inscription in seen_inscriptions:raise ValueError('Conflicting collection records.')
        seen_ids.add(number);seen_inscriptions.add(inscription)
        if inscription not in held:continue
        info=lookup(inscription)
        if info.get('address')!=address:continue
        match=re.fullmatch(r'([a-f0-9]{64}):(0|[1-9][0-9]*):(0|[1-9][0-9]*)',info.get('satpoint',''))
        if not match:continue
        txid,index,offset=match.groups()
        output=output_lookup(txid,int(index))
        if output.get('spent') or output.get('address')!=address or not output.get('confirmed'):continue
        if int(offset)>=integer(output.get('value')):continue
        assets.append({'edition':number,'inscription':inscription,'address':address,
                       'outpoint':txid+':'+index,'evidence':'Registry + ord + Esplora (indexer reported)'})
    return sorted(assets,key=lambda asset:asset['edition'])

def sync_address(address,ord_url,reader=read_json):
    validate_address(address);ord_url=endpoint(ord_url)
    bitcoin=reader('https://mempool.space/api/address/'+address)
    result={'balance':balances(bitcoin),'assets':None,'asset_error':None,'history':None}
    try:
        transactions=reader('https://mempool.space/api/address/'+address+'/txs')
        if not isinstance(transactions,list):raise ValueError('Invalid transaction history.')
        history=[]
        for tx in transactions[:25]:
            if not re.fullmatch(r'[a-f0-9]{64}',tx.get('txid','')):raise ValueError('Invalid transaction ID.')
            received=sum(integer(out['value']) for out in tx['vout'] if out.get('scriptpubkey_address')==address)
            sent=sum(integer(vin['prevout']['value']) for vin in tx['vin'] if vin.get('prevout',{}).get('scriptpubkey_address')==address)
            history.append({'txid':tx['txid'],'change':received-sent,'confirmed':tx.get('status',{}).get('confirmed') is True})
        result['history']=history
    except Exception:pass
    try:
        registry=reader('https://segq.vercel.app/api/mint/editions')['records']
        held=reader(ord_url+'/address/'+address)['inscriptions']
        def lookup(inscription):return reader(ord_url+'/inscription/'+inscription)
        tx_cache={}
        def output(txid,index):
            if txid not in tx_cache:tx_cache[txid]=reader('https://mempool.space/api/tx/'+txid)
            tx=tx_cache[txid]
            if index>=len(tx['vout']):raise ValueError('Invalid inscription location.')
            value=tx['vout'][index]
            spent=reader('https://mempool.space/api/tx/'+txid+'/outspend/'+str(index))
            return {'address':value.get('scriptpubkey_address'),'value':value['value'],
                    'confirmed':tx.get('status',{}).get('confirmed') is True,'spent':spent.get('spent') is not False}
        result['assets']=segq_assets(registry,held,address,lookup,output)
    except Exception:
        result['asset_error']='Asset index unavailable. No ownership count is asserted.'
    return result

class PublicStore:
    """Persist only public addresses; imported private files are never copied here."""
    def __init__(self,path):
        self.path=Path(path);self.accounts=[];self.ord_url='http://127.0.0.1:8080'
        if self.path.exists():
            raw=self.path.read_bytes()
            if len(raw)>MAX_JSON:raise ValueError('Wallet address file is too large.')
            data=json.loads(raw)
            if data.get('format')!='segq-public-wallet-v1':raise ValueError('Unknown wallet format.')
            self.ord_url=endpoint(data.get('ord_url',self.ord_url))
            addresses=set()
            for item in data.get('accounts',[]):
                addr=validate_address(item['address'])
                if addr in addresses:raise ValueError('Duplicate address in wallet.')
                addresses.add(addr)
                # A claim in an editable public file is never a local PQSB verification.
                self.accounts.append({'address':addr,'label':str(item.get('label','Vault'))[:60]})
    def add(self,address,label):
        validate_address(address)
        if any(item['address']==address for item in self.accounts):raise ValueError('This address is already in your wallet.')
        account={'address':address,'label':str(label).strip()[:60] or 'Vault'}
        self.accounts.append(account)
        try:self.save()
        except Exception:self.accounts.remove(account);raise
        return account
    def save(self):
        data={'format':'segq-public-wallet-v1','ord_url':endpoint(self.ord_url),
              'accounts':[{'address':a['address'],'label':a['label']} for a in self.accounts]}
        self.path.parent.mkdir(parents=True,exist_ok=True)
        temp=None
        try:
            with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',dir=self.path.parent,delete=False) as file:
                temp=file.name;json.dump(data,file,ensure_ascii=False,indent=2);file.flush();os.fsync(file.fileno())
            os.replace(temp,self.path);temp=None
        finally:
            if temp:Path(temp).unlink(missing_ok=True)
