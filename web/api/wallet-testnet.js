import {validateAddress} from '../public/wallet-app/core.js';
const BASE='https://mempool.space/testnet4/api';
export default async function handler(req,res){
 res.setHeader('Content-Type','application/json');res.setHeader('Cache-Control','no-store');res.setHeader('X-Content-Type-Options','nosniff');const send=(status,data)=>{res.statusCode=status;res.end(JSON.stringify(data));};
 let path,method='GET',body;
 if(req.method==='POST'){
  if(req.headers.origin!=='https://segq.vercel.app')return send(403,{error:'Open the wallet directly to submit a testnet transaction.'});
  try{const data=typeof req.body==='string'?JSON.parse(req.body):req.body;if(data?.policy!=='one-time-v2')return send(409,{error:'Reload SegQ Wallet to use the current one-time key policy.'});if(!data||typeof data.hex!=='string'||data.hex.length>400000||data.hex.length%2||!/^[a-f0-9]+$/.test(data.hex))throw Error();body=data.hex;}catch{return send(400,{error:'Invalid testnet transaction.'});}path='/tx';method='POST';
 }else if(req.method==='GET'){
  const q=new URL(req.url,'https://segq.vercel.app').searchParams,kind=q.get('kind');
  if(['address','history','utxo'].includes(kind)){let address;try{address=validateAddress(q.get('address'),'tb');}catch{return send(400,{error:'Invalid testnet address.'});}path='/address/'+address+(kind==='history'?'/txs':kind==='utxo'?'/utxo':'');}
  else if(['hex','outspend','txstatus'].includes(kind)){const txid=q.get('txid');if(!/^[a-f0-9]{64}$/.test(txid||''))return send(400,{error:'Invalid transaction ID.'});path='/tx/'+txid;if(kind==='hex')path+='/hex';else if(kind==='txstatus')path+='/status';else{const index=q.get('vout');if(!/^(0|[1-9][0-9]{0,5})$/.test(index||''))return send(400,{error:'Invalid output index.'});path+='/outspend/'+index;}}
  else return send(400,{error:'Unsupported testnet query.'});
 }else return send(405,{error:'Unsupported method.'});
 try{const response=await fetch(BASE+path,{method,body,headers:{Accept:'application/json','Content-Type':method==='POST'?'text/plain':'application/json'},redirect:'error',signal:AbortSignal.timeout(25000)});if(!response.ok)return send(503,{error:method==='POST'?'Testnet broadcast rejected or unavailable. Check the transaction ID before retrying.':'Testnet indexer unavailable.'});const reader=response.body.getReader(),chunks=[];let size=0;for(;;){const {done,value}=await reader.read();if(done)break;size+=value.length;if(size>4*1024*1024){await reader.cancel();throw Error();}chunks.push(value);}const raw=Buffer.concat(chunks).toString('utf8');if(method==='POST'){if(!/^[a-f0-9]{64}$/.test(raw))throw Error();return send(200,{txid:raw});}return send(200,{data:path.endsWith('/hex')?raw:JSON.parse(raw)});}catch{return send(503,{error:'Testnet connection unavailable. If you sent a transaction, check its txid before retrying.'});}
}
