import {validateAddress} from '../public/wallet-app/core.js';
export default async function handler(req,res){
 res.setHeader('Cache-Control','no-store');res.setHeader('Content-Type','application/json');
 const send=(status,data)=>{res.statusCode=status;res.end(JSON.stringify(data));};
 if(req.method!=='GET')return send(405,{error:'GET only.'});
 const url=new URL(req.url,'https://segq.vercel.app');let address;
 try{if(url.searchParams.getAll('address').length!==1)throw Error();address=validateAddress(url.searchParams.get('address'));}catch{return send(400,{error:'Invalid public address.'});}
 const kind=url.searchParams.get('kind');if(!['balance','history'].includes(kind))return send(400,{error:'Invalid query.'});
 for(const origin of ['https://mempool.space','https://blockstream.info']){
  try{const response=await fetch(origin+'/api/address/'+address+(kind==='history'?'/txs':''),{redirect:'error',signal:AbortSignal.timeout(12000),headers:{Accept:'application/json'}});
   if(!response.ok)throw Error();const reader=response.body.getReader(),chunks=[];let size=0;for(;;){const {done,value}=await reader.read();if(done)break;size+=value.length;if(size>4*1024*1024){await reader.cancel();throw Error();}chunks.push(value);}const data=JSON.parse(Buffer.concat(chunks).toString('utf8'));
   return send(200,{data,source:new URL(origin).hostname});
  }catch{}
 }
 return send(503,{error:'Bitcoin indexers unavailable.'});
}
