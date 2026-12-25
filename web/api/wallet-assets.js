import {validateAddress,sats} from '../public/wallet-app/core.js';
const ID=/^[a-f0-9]{64}i(?:0|[1-9][0-9]{0,9})$/;
export async function collectAssets(address,read){
 validateAddress(address);
 const registry=await read('https://segq.vercel.app/api/mint/editions');
 if(!Array.isArray(registry.records)||registry.records.length>3333)throw Error('Invalid registry.');
 const ids=new Set(),editions=new Set(),issued=[];
 for(const record of registry.records){
  if(record.inscription==null||record.inscription==='')continue;
  if(!Number.isInteger(record.id)||record.id<1||record.id>3333||!ID.test(record.inscription)||ids.has(record.inscription)||editions.has(record.id))throw Error('Invalid or conflicting registry.');
  ids.add(record.inscription);editions.add(record.id);issued.push(record);
 }
 // An empty, successfully read issuance registry is a complete empty match.
 if(!issued.length)return [];
 const holdings=await read('https://ordinals.com/address/'+address);
 if(!Array.isArray(holdings.inscriptions)||holdings.inscriptions.length>10000||holdings.more===true||holdings.inscriptions.some(id=>typeof id!=='string'||!ID.test(id)))throw Error('Incomplete ownership index.');
 const held=new Set(holdings.inscriptions),matches=issued.filter(record=>held.has(record.inscription));
 if(matches.length>100)throw Error('Too many matches for one lookup.');
 const assets=[];let cursor=0;
 async function worker(){while(cursor<matches.length){const record=matches[cursor++],info=await read('https://ordinals.com/inscription/'+record.inscription);
  if(info.address!==address)throw Error('Ownership index changed during lookup.');
  const point=/^([a-f0-9]{64}):(0|[1-9][0-9]*):(0|[1-9][0-9]*)$/.exec(info.satpoint||'');
  if(!point)throw Error('Invalid inscription location.');
  const [,txid,index,offset]=point;
  const tx=await read('https://mempool.space/api/tx/'+txid),spent=await read('https://mempool.space/api/tx/'+txid+'/outspend/'+index);
  const output=tx.vout?.[Number(index)];
  if(!output||output.scriptpubkey_address!==address||spent.spent!==false||tx.status?.confirmed!==true||!Number.isSafeInteger(Number(offset))||Number(offset)>=sats(output.value))throw Error('Ownership output is not confirmed and unspent.');
  assets.push({edition:record.id,inscription:record.inscription,outpoint:txid+':'+index});
 }}
 await Promise.all(Array.from({length:Math.min(4,matches.length)},worker));return assets.sort((a,b)=>a.edition-b.edition);
}
export default async function handler(req,res){res.setHeader('Content-Type','application/json');res.setHeader('Cache-Control','no-store');res.statusCode=410;res.end(JSON.stringify({error:'Collectible gameplay is retired. No new token has been issued.'}));}
