import {p2wpkh,Transaction,Address,TEST_NETWORK,utils} from '@scure/btc-signer';
export const FORMAT='segq-one-time-wallet-v2';
const LIMIT=100,ENC=new TextEncoder(),DEC=new TextDecoder(),AAD=ENC.encode(FORMAT+'|testnet4');
const toHex=bytes=>Array.from(bytes,n=>n.toString(16).padStart(2,'0')).join('');
const fromHex=s=>{if(typeof s!=='string'||!s.length||s.length%2||!/^[a-f0-9]+$/.test(s))throw Error('Invalid hexadecimal data.');return Uint8Array.from(s.match(/../g),v=>parseInt(v,16));};
const b64=bytes=>{let text='';for(let i=0;i<bytes.length;i+=8192)text+=String.fromCharCode(...bytes.subarray(i,i+8192));return btoa(text);};
const from64=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0));
// The signer library generates an independent CSPRNG secret for every key.
// There is no mnemonic, HD root, xprv or deterministic child-key derivation.
import {secp256k1} from '@noble/curves/secp256k1.js';
function payment(secret){const key=fromHex(secret);try{return p2wpkh(secp256k1.getPublicKey(key,true),TEST_NETWORK);}finally{key.fill(0);}}
export function newKey(){const key=utils.randomPrivateKeyBytes();try{const secret=toHex(key);return {id:crypto.randomUUID(),address:payment(secret).address,secret,state:'fresh',createdAt:Date.now(),txid:null};}finally{key.fill(0);}}
export function newWallet(){const key=newKey();return {format:FORMAT,network:'testnet4',revision:1,activeId:key.id,keys:[key],pending:[]};}
export function validateWallet(wallet){
 if(wallet&&Object.keys(wallet).some(k=>!['format','network','revision','activeId','keys','pending'].includes(k)))throw Error('Unexpected wallet field. Master seeds and permanent root keys are unsupported.');
 if(!wallet||wallet.format!==FORMAT||wallet.network!=='testnet4'||!Number.isSafeInteger(wallet.revision)||wallet.revision<1||!Array.isArray(wallet.keys)||wallet.keys.length<1||wallet.keys.length>LIMIT||!Array.isArray(wallet.pending)||wallet.pending.length>LIMIT)throw Error('Unsupported one-time wallet backup.');
 const ids=new Set(),addresses=new Set();for(const key of wallet.keys){
  if(Object.keys(key).some(k=>!['id','address','secret','state','createdAt','txid'].includes(k))||typeof key.id!=='string'||key.id.length>128||ids.has(key.id)||typeof key.address!=='string'||addresses.has(key.address)||!['fresh','funded','used','retired'].includes(key.state))throw Error('Duplicate or invalid key record.');ids.add(key.id);addresses.add(key.address);
  Address(TEST_NETWORK).decode(key.address);
  if(key.state==='retired'){if(key.secret!==null)throw Error('Retired keys must have no stored secret.');}
  else if(typeof key.secret!=='string'||!/^[a-f0-9]{64}$/.test(key.secret)||payment(key.secret).address!==key.address)throw Error('Key does not match its address.');
  if(['used','retired'].includes(key.state)&&!/^[a-f0-9]{64}$/.test(key.txid||''))throw Error('Missing one-time spend record.');
 }
 if(!wallet.keys.some(k=>k.id===wallet.activeId&&k.state==='fresh'))throw Error('Active receiving key is not fresh.');
 for(const p of wallet.pending)if(!/^[a-f0-9]{64}$/.test(p.txid||'')||typeof p.hex!=='string'||p.hex.length>400000||!/^[a-f0-9]+$/.test(p.hex)||!Array.isArray(p.keyIds)||p.keyIds.some(id=>!ids.has(id))||Transaction.fromRaw(fromHex(p.hex)).id!==p.txid)throw Error('Invalid pending transaction record.');
 return wallet;
}
async function cipherKey(password,salt){if(typeof password!=='string'||password.length<12)throw Error('Use at least 12 password characters.');const base=await crypto.subtle.importKey('raw',ENC.encode(password),'PBKDF2',false,['deriveKey']);return crypto.subtle.deriveKey({name:'PBKDF2',hash:'SHA-256',iterations:600000,salt},base,{name:'AES-GCM',length:256},false,['encrypt','decrypt']);}
export async function seal(wallet,password){
 validateWallet(wallet);const salt=crypto.getRandomValues(new Uint8Array(16)),iv=crypto.getRandomValues(new Uint8Array(12)),key=await cipherKey(password,salt),plain=ENC.encode(JSON.stringify(wallet));
 try{return {format:FORMAT,network:'testnet4',revision:wallet.revision,kdf:'PBKDF2-SHA256',iterations:600000,cipher:'AES-256-GCM',salt:b64(salt),iv:b64(iv),ciphertext:b64(new Uint8Array(await crypto.subtle.encrypt({name:'AES-GCM',iv,additionalData:AAD},key,plain)))};}finally{plain.fill(0);}
}
export async function open(record,password){
 if(!record||record.format!==FORMAT||record.network!=='testnet4'||record.iterations!==600000||record.kdf!=='PBKDF2-SHA256'||record.cipher!=='AES-256-GCM'||typeof record.ciphertext!=='string'||record.ciphertext.length>2000000)throw Error('Use a version 2 one-time encrypted backup. Seed-wallet backups are preserved separately.');
 let plain;try{const salt=from64(record.salt),iv=from64(record.iv);if(salt.length!==16||iv.length!==12)throw Error();const key=await cipherKey(password,salt);plain=new Uint8Array(await crypto.subtle.decrypt({name:'AES-GCM',iv,additionalData:AAD},key,from64(record.ciphertext)));const wallet=validateWallet(JSON.parse(DEC.decode(plain)));if(wallet.revision!==record.revision)throw Error();return wallet;}catch{throw Error('Incorrect password, unsupported backup or altered wallet.');}finally{plain?.fill(0);}
}
export const spendable=wallet=>wallet.keys.filter(k=>k.state==='fresh'||k.state==='funded');
export const active=wallet=>wallet.keys.find(k=>k.id===wallet.activeId&&k.state==='fresh');
export function rotateFunded(wallet,addresses){
 validateWallet(wallet);const current=active(wallet);if(!addresses.has(current.address))return false;if(wallet.keys.length>=LIMIT)throw Error('Key pool limit reached. Export your backup before continuing.');current.state='funded';const next=newKey();wallet.keys.push(next);wallet.activeId=next.id;wallet.revision++;return true;
}
export const btc=n=>{n=BigInt(n);return (n<0n?'-':'')+(n<0n?-n:n)/100000000n+'.'+((n<0n?-n:n)%100000000n).toString().padStart(8,'0');};
export function amount(value){if(!/^(0|[1-9][0-9]{0,7})(\.[0-9]{1,8})?$/.test(value))throw Error('Use up to eight decimal places.');const [a,b='']=value.split('.'),n=BigInt(a)*100000000n+BigInt(b.padEnd(8,'0'));if(n<546n||n>2100000000000000n)throw Error('Amount must be at least 546 sats and within Bitcoin supply.');return n;}
export function recipient(value){if(typeof value!=='string'||value!==value.toLowerCase()||!value.startsWith('tb1')||!['wpkh','wsh','tr'].includes(Address(TEST_NETWORK).decode(value).type))throw Error('Enter a native SegWit or Taproot Testnet4 address.');return value;}
export function prepare(wallet,destination,value,rate,coins){
 validateWallet(wallet);recipient(destination);if(wallet.pending.length)throw Error('Resolve the previous pending transaction before signing again.');if(wallet.keys.some(k=>k.address===destination))throw Error('Choose an external recipient.');if(typeof value!=='bigint'||value<546n||!Number.isInteger(rate)||rate<1||rate>100)throw Error('Invalid amount or fee.');
 if(!Array.isArray(coins)||!coins.length||coins.length>20)throw Error('Use 1�C20 confirmed outputs. No output may be silently omitted.');
 const fresh=spendable(wallet),seen=new Set(),inputs=[];let total=0n;
 for(const coin of coins){
  const id=coin.txid+':'+coin.vout;if(!/^[a-f0-9]{64}$/.test(coin.txid)||!Number.isInteger(coin.vout)||coin.vout<0||!Number.isSafeInteger(coin.value)||coin.value<=0||coin.status?.confirmed!==true||seen.has(id))throw Error('Invalid, pending or duplicate input.');seen.add(id);
  const raw=fromHex(coin.hex),tx=Transaction.fromRaw(raw,{allowUnknownInputs:true,allowUnknownOutputs:true});if(tx.id!==coin.txid||coin.vout>=tx.outputsLength)throw Error('Previous transaction mismatch.');const out=tx.getOutput(coin.vout),owner=fresh.find(k=>toHex(payment(k.secret).script)===toHex(out.script));if(!owner||out.amount!==BigInt(coin.value))throw Error('Input is not controlled by an unused key or its amount changed.');inputs.push({...coin,raw,keyId:owner.id,script:out.script});total+=out.amount;
 }
 const next=newKey();let fee=BigInt(rate*(12+69*inputs.length+86)),change=total-value-fee;if(change<0n)throw Error('Insufficient confirmed test coins.');if(change<546n){fee+=change;change=0n;}if(fee>100000n)throw Error('Fee exceeds 100,000 sats.');
 const tx=new Transaction({strictPrevoutValidation:true});for(const c of inputs)tx.addInput({txid:c.txid,index:c.vout,nonWitnessUtxo:c.raw,witnessUtxo:{script:c.script,amount:BigInt(c.value)},sequence:0xffffffff});tx.addOutputAddress(destination,value,TEST_NETWORK);if(change)tx.addOutputAddress(next.address,change,TEST_NETWORK);
 return {tx,inputs,next,destination,value,fee,change,rate,revision:wallet.revision,createdAt:Date.now()};
}
// Persist the reservation BEFORE exposing any signature. A failed signing or
// storage operation leaves the old key unusable, rather than silently retrying it.
export function reserve(wallet,plan){
 validateWallet(wallet);if(wallet.revision!==plan.revision||Date.now()-plan.createdAt>120000||wallet.pending.length)throw Error('Preview expired or wallet changed.');if(wallet.keys.length>=LIMIT)throw Error('Key pool limit reached.');
 if(plan.tx.fee!==plan.fee||plan.tx.getOutputAddress(0,TEST_NETWORK)!==plan.destination||plan.tx.getOutput(0).amount!==plan.value||plan.tx.outputsLength!==(plan.change?2:1)||(plan.change&&(plan.tx.getOutputAddress(1,TEST_NETWORK)!==plan.next.address||plan.tx.getOutput(1).amount!==plan.change)))throw Error('Transaction changed after review.');
 const txid=plan.tx.id,keys=[...new Set(plan.inputs.map(i=>i.keyId))];for(const id of keys){const key=wallet.keys.find(k=>k.id===id);if(!key||!['fresh','funded'].includes(key.state))throw Error('A signing key has already been consumed.');}
 for(const id of keys){const key=wallet.keys.find(k=>k.id===id);key.state='used';key.txid=txid;}
 wallet.keys.push(plan.next);wallet.activeId=plan.next.id;wallet.revision++;return {txid,keyIds:keys};
}
export function signReserved(wallet,plan,reservation){
 if(wallet.revision!==plan.revision+1||reservation.txid!==plan.tx.id||wallet.pending.length)throw Error('Invalid signing reservation.');
 for(let i=0;i<plan.inputs.length;i++){const key=wallet.keys.find(k=>k.id===plan.inputs[i].keyId);if(key?.state!=='used'||key.txid!==reservation.txid||!key.secret)throw Error('Signing key unavailable.');const bytes=fromHex(key.secret);try{plan.tx.signIdx(bytes,i);}finally{bytes.fill(0);}}
 plan.tx.finalize();if(plan.tx.id!==reservation.txid||plan.tx.fee!==plan.fee||BigInt(plan.tx.vsize*plan.rate)>plan.fee)throw Error('Signed transaction validation failed.');const entry={txid:plan.tx.id,hex:plan.tx.hex,keyIds:reservation.keyIds,createdAt:Date.now()};wallet.pending.push(entry);wallet.revision++;return entry;
}
export function retire(wallet,txid){
 const pending=wallet.pending.find(p=>p.txid===txid);if(!pending)throw Error('No pending transaction.');for(const id of pending.keyIds){const key=wallet.keys.find(k=>k.id===id);if(key?.state!=='used'||key.txid!==txid)throw Error('Key state mismatch.');key.secret=null;key.state='retired';}wallet.pending=wallet.pending.filter(p=>p.txid!==txid);wallet.revision++;validateWallet(wallet);
}

