import {generateMnemonic,validateMnemonic,mnemonicToSeedSync} from '@scure/bip39';
import {wordlist} from '@scure/bip39/wordlists/english.js';
import {HDKey} from '@scure/bip32';
import {p2wpkh,Transaction,Address,TEST_NETWORK} from '@scure/btc-signer';
const hex=b=>Array.from(b,x=>x.toString(16).padStart(2,'0')).join('');
export const unhex=s=>{if(typeof s!=='string'||s.length%2||!/^[a-f0-9]+$/i.test(s))throw Error('Invalid transaction encoding.');return Uint8Array.from(s.match(/../g),x=>parseInt(x,16));};
export const normalize=s=>String(s).trim().toLowerCase().split(/\s+/).join(' ');
export function newPhrase(){return generateMnemonic(wordlist,256);}
export function derive(phrase){
 phrase=normalize(phrase);if(!validateMnemonic(phrase,wordlist))throw Error('Recovery phrase checksum is invalid. Use an English BIP39 phrase.');
 const seed=mnemonicToSeedSync(phrase),root=HDKey.fromMasterSeed(seed);seed.fill(0);
 try{return [0,1].map(branch=>{const path=`m/84'/1'/0'/${branch}/0`,child=root.derive(path),payment=p2wpkh(child.publicKey,TEST_NETWORK);const key=new Uint8Array(child.privateKey);child.wipePrivateData();return {path,address:payment.address,script:payment.script,key};});}finally{root.wipePrivateData();}
}
const b64=b=>btoa(String.fromCharCode(...b));
const unb64=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0));
const AAD=new TextEncoder().encode('SegQ Wallet | encrypted seed | v1 | testnet4');
async function aes(password,salt){if(typeof password!=='string'||password.length<12)throw Error('Use a password with at least 12 characters.');const material=await crypto.subtle.importKey('raw',new TextEncoder().encode(password),'PBKDF2',false,['deriveKey']);return crypto.subtle.deriveKey({name:'PBKDF2',salt,iterations:600000,hash:'SHA-256'},material,{name:'AES-GCM',length:256},false,['encrypt','decrypt']);}
export async function encrypt(phrase,password){
 const accounts=derive(phrase);accounts.forEach(a=>a.key.fill(0));
 const salt=crypto.getRandomValues(new Uint8Array(16)),iv=crypto.getRandomValues(new Uint8Array(12)),key=await aes(password,salt);
 const plain=new TextEncoder().encode(JSON.stringify({mnemonic:normalize(phrase),network:'testnet4',path:"m/84'/1'/0'"}));
 try{const ciphertext=await crypto.subtle.encrypt({name:'AES-GCM',iv,additionalData:AAD},key,plain);return {format:'segq-encrypted-wallet-v1',network:'testnet4',kdf:'PBKDF2-SHA256',iterations:600000,cipher:'AES-256-GCM',salt:b64(salt),iv:b64(iv),ciphertext:b64(new Uint8Array(ciphertext))};}finally{plain.fill(0);}
}
export async function decrypt(record,password){
 if(!record||record.format!=='segq-encrypted-wallet-v1'||record.network!=='testnet4'||record.iterations!==600000||record.kdf!=='PBKDF2-SHA256'||record.cipher!=='AES-256-GCM'||typeof record.ciphertext!=='string'||record.ciphertext.length>10000)throw Error('Unsupported wallet backup.');
 try{const salt=unb64(record.salt),iv=unb64(record.iv);if(salt.length!==16||iv.length!==12)throw Error();const key=await aes(password,salt);const plain=new Uint8Array(await crypto.subtle.decrypt({name:'AES-GCM',iv,additionalData:AAD},key,unb64(record.ciphertext)));let data;try{data=JSON.parse(new TextDecoder().decode(plain));}finally{plain.fill(0);}if(data.network!=='testnet4'||data.path!=="m/84'/1'/0'")throw Error();const accounts=derive(data.mnemonic);accounts.forEach(a=>a.key.fill(0));return data.mnemonic;}catch{throw Error('Incorrect password or modified backup.');}
}
export function parseAmount(value){if(!/^(0|[1-9][0-9]{0,7})(\.[0-9]{1,8})?$/.test(value))throw Error('Enter an amount with up to eight decimal places.');const [a,b='']=value.split('.');const n=BigInt(a)*100000000n+BigInt(b.padEnd(8,'0'));if(n<546n||n>2100000000000000n)throw Error('Amount must be at least 546 sats and within Bitcoin supply.');return n;}
export const formatBTC=n=>`${BigInt(n)/100000000n}.${(BigInt(n)%100000000n).toString().padStart(8,'0')}`;
export function validateRecipient(address){if(typeof address!=='string'||address!==address.toLowerCase()||!address.startsWith('tb1'))throw Error('Use a native SegWit or Taproot testnet address (tb1).');const decoded=Address(TEST_NETWORK).decode(address);if(!['wpkh','wsh','tr'].includes(decoded.type))throw Error('Unsupported destination.');return address;}
export function prepare({accounts,recipient,amount,rate,coins}){
 validateRecipient(recipient);if(!Array.isArray(accounts)||accounts.length!==2||accounts.some(a=>!a.address.startsWith('tb1')))throw Error('Testnet accounts only.');
 if(accounts.some(a=>a.address===recipient))throw Error('Choose a recipient outside this wallet.');
 if(typeof amount!=='bigint'||amount<546n||amount>2100000000000000n)throw Error('Invalid amount.');
 if(!Number.isInteger(rate)||rate<1||rate>100)throw Error('Fee rate must be 1�C100 sat/vB.');
 if(!Array.isArray(coins)||coins.length>200)throw Error('Unsupported UTXO set.');
 const seen=new Set(),verified=[];
 for(const coin of coins){
  if(!/^[a-f0-9]{64}$/.test(coin.txid)||!Number.isInteger(coin.vout)||coin.vout<0||!Number.isSafeInteger(coin.value)||coin.value<=0||coin.status?.confirmed!==true)throw Error('Invalid or unconfirmed input.');
  const id=coin.txid+':'+coin.vout;if(seen.has(id))throw Error('Duplicate input.');seen.add(id);
  const raw=unhex(coin.hex),previous=Transaction.fromRaw(raw,{allowUnknownOutputs:true,allowUnknownInputs:true});if(previous.id!==coin.txid||coin.vout>=previous.outputsLength)throw Error('Previous transaction does not match input.');
  const out=previous.getOutput(coin.vout),account=accounts.find(a=>hex(a.script)===hex(out.script));if(!account||out.amount!==BigInt(coin.value))throw Error('Previous output amount or ownership mismatch.');
  verified.push({...coin,raw,account});
 }
 // Largest confirmed outputs first, limited to 20 inputs. The caller supplies every previous tx.
 verified.sort((a,b)=>b.value-a.value);let total=0n,selected=[],fee=0n,change=0n;
 for(const coin of verified.slice(0,20)){selected.push(coin);total+=BigInt(coin.value);fee=BigInt(rate*(12+69*selected.length+2*43));if(total>=amount+fee){change=total-amount-fee;break;}}
 if(total<amount+fee||!selected.length)throw Error('Insufficient confirmed testnet funds, including fees.');
 if(change<546n){fee+=change;change=0n;}if(fee>100000n)throw Error('Fee exceeds the 100,000 sat safety limit.');
 const tx=new Transaction({strictPrevoutValidation:true});for(const c of selected)tx.addInput({txid:c.txid,index:c.vout,nonWitnessUtxo:c.raw,witnessUtxo:{script:c.account.script,amount:BigInt(c.value)},sequence:0xfffffffd});
 tx.addOutputAddress(recipient,amount,TEST_NETWORK);if(change)tx.addOutputAddress(accounts[1].address,change,TEST_NETWORK);
 return {tx,recipient,amount,fee,change,changeAddress:accounts[1].address,rate,selected,total,createdAt:Date.now()};
}
export function sign(plan){
 if(Date.now()-plan.createdAt>120000)throw Error('Transaction preview expired. Review a new transaction.');
 if(plan.tx.fee!==plan.fee||plan.tx.outputsLength!==(plan.change?2:1)||plan.tx.getOutputAddress(0,TEST_NETWORK)!==plan.recipient||plan.tx.getOutput(0).amount!==plan.amount)throw Error('Transaction changed after review.');
 if(plan.change&&(plan.tx.getOutputAddress(1,TEST_NETWORK)!==plan.changeAddress||plan.tx.getOutput(1).amount!==plan.change))throw Error('Change destination changed.');
 for(let i=0;i<plan.selected.length;i++)plan.tx.signIdx(plan.selected[i].account.key,i);
 plan.tx.finalize();if(plan.tx.fee!==plan.fee||plan.tx.vsize*plan.rate>Number(plan.fee))throw Error('Final fee validation failed.');
 return {hex:plan.tx.hex,id:plan.tx.id,psbt:b64(plan.tx.toPSBT()),vsize:plan.tx.vsize};
}

