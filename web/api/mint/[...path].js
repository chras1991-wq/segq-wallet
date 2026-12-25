const BACKEND='https://uniwall-absent-witness.achanzo.chatgpt.site';
const READ=/^\/api\/mint\/(config|editions|orders\/[a-f0-9]{64})$/;
const WRITE=/^\/api\/mint\/(challenge|orders|recover-challenge|recover|orders\/[a-f0-9]{64}\/(quote|payment-challenge|start-payment|payment))$/;
export default async function handler(req,res){
 res.setHeader('Cache-Control','no-store');res.setHeader('Content-Type','application/json');res.setHeader('X-Content-Type-Options','nosniff');
 const send=(status,error)=>{res.statusCode=status;res.end(JSON.stringify({error}))};
 const route=new URL(req.url,'https://segq.vercel.app').pathname;
 if(req.method!=='GET'||!/^\/api\/mint\/orders\/[a-f0-9]{64}$/.test(route))return send(410,'Collectible issuance is retired. Only existing order status can be read.');
 const read=req.method==='GET'&&READ.test(route),write=req.method==='POST'&&WRITE.test(route);
 if(!read&&!write)return send(404,'Endpoint not found.');
 const publicOrigin=process.env.SEGQ_PUBLIC_ORIGIN;
 if(!publicOrigin||!process.env.SEGQ_BACKEND_ACCESS_TOKEN||!process.env.SEGQ_GATEWAY_TOKEN)return send(503,'Mint connection is being configured.');
 if(write&&req.headers.origin!==publicOrigin)return send(403,'Open the mint page directly before continuing.');
 let body;
 if(write){
  try{
   if(req.body!==undefined)body=typeof req.body==='string'?req.body:JSON.stringify(req.body);
   else{body='';for await(const part of req){body+=part;if(Buffer.byteLength(body)>16384)return send(413,'Request too large.')}}
   if(Buffer.byteLength(body)>16384)return send(413,'Request too large.');JSON.parse(body);
  }catch{return send(400,'Invalid request.')}
 }
 const headers={'Content-Type':'application/json',Origin:publicOrigin,'OAI-Sites-Authorization':'Bearer '+process.env.SEGQ_BACKEND_ACCESS_TOKEN,'X-SegQ-Gateway-Token':process.env.SEGQ_GATEWAY_TOKEN};
 const client=String(req.headers['x-vercel-forwarded-for']||'').split(',')[0].trim();
 if(/^[a-f0-9:.]{3,80}$/i.test(client))headers['X-SegQ-Client']=client;
 if(/^[a-f0-9]{64}$/.test(req.headers['x-order-token']||''))headers['X-Order-Token']=req.headers['x-order-token'];
 try{
  const response=await fetch(BACKEND+route,{method:req.method,headers,body,redirect:'error',signal:AbortSignal.timeout(55000)});
  if(!response.headers.get('Content-Type')?.includes('application/json'))return send(503,'The mint connection is temporarily unavailable. Keep your private order file.');
  const data=await response.text();if(data.length>1024*1024)return send(503,'Mint response is unavailable.');
  JSON.parse(data);res.statusCode=response.status;res.end(data);
 }catch{return send(503,'The mint connection is temporarily unavailable. Keep your private order file and refresh its status.')}
}
