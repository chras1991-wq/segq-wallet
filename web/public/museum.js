const still=matchMedia("(prefers-reduced-motion:reduce)")
const stops=['wallet-app','bitcoin','keys','ai','risk','mechanism','start','focusWork','ledger']
rail.innerHTML=stops.map((id,i)=>'<a href="#'+id+'"><span>'+(i?String(i).padStart(2,'0'):'Q')+'</span> '+['Wallet','Bitcoin','Keys & hashes','AI research','Quantum risk','SegWit PQSB','Local vault','Collection','Mint rules'][i]+'</a>').join('')
let active=-1
function track(){
 let k=Math.max(0,stops.findLastIndex(id=>$(id).getBoundingClientRect().top<innerHeight*.36))
 if(k===active)return;active=k
 Array.from(rail.children).forEach((a,i)=>a.classList.toggle('selected',i===k))
 if(innerWidth<880)rail.scrollLeft=rail.children[k].offsetLeft-rail.clientWidth/3
}
addEventListener('scroll',track,{passive:true});track()
amount.oninput=()=>{pay.textContent='Pay '+Number(amount.value).toLocaleString('en-US');$('change').textContent='Change '+(49000-amount.value).toLocaleString('en-US')}
amount.oninput()
async function bits(s){const bytes=new Uint8Array(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(s)));return [...bytes].map(v=>v.toString(2).padStart(8,'0')).join('')}
const blocks=s=>[...s].map(bit=>'<i class="b'+bit+'"></i>').join('')
message.oninput=async()=>{
 let v=message.value,[a,b]=await Promise.all([bits('Bitcoin'),bits(v)])
 if(message.value!==v)return
 baseBits.innerHTML=blocks(a);editBits.innerHTML=blocks(b)
 diff.textContent=[...b].filter((x,i)=>x!==a[i]).length+' of 256 bits changed'
 finger.textContent=BigInt('0b'+b).toString(16).padStart(64,'0')
};message.oninput()
function display(el,items){
 el.innerHTML='<div class="links"></div><div class="chain"></div><p aria-live="polite"></p>'
 let [tabs,chain,copy]=el.children
 items.forEach(([title,steps,text],i)=>{
 let b=document.createElement('button');b.textContent=title;tabs.append(b)
 b.onclick=()=>{for(let t of tabs.children)t.setAttribute('aria-pressed',t===b)
 chain.innerHTML=steps.split('|').map(x=>'<strong>'+x+'</strong>').join('<span>→</span>');copy.textContent=text
 if(!still.matches)chain.animate([{opacity:.2},{opacity:1}],350)}
 });tabs.firstChild.click()
}
display(threat,[
 ['Taproot','Public key|Shor’s algorithm|Forged signature','A Taproot output exposes an elliptic-curve public key at creation. Shor could solve the discrete logarithm problem that keeps the private key secret. The required machine is still hypothetical.'],
 ['Key hash','Hidden key|Spend reveals key|Race to confirm','A fresh P2WPKH address hides the public key behind a hash until you spend. A fast attacker could race that spend. Reusing a revealed key leaves other coins exposed.'],
 ['Hash search','Known digest|Grover’s algorithm|Matching input','Grover speeds up guessing. In an ideal model, searching for a SHA-256 preimage takes roughly 2¹²⁸ quantum queries instead of 2²⁵⁶ classical guesses. This is not a security rating for the whole vault.']
])
display(vaultFlow,[
 ['1 · Create','Private numbers|Spending script|Vault address','Your device generates secrets. The script checks commitments to them. Its SHA-256 fingerprint becomes the witness program in a P2WSH address. Keep the backup offline. Share only the address.'],
 ['2 · Issue','Taproot reveal|First sat|Vault output','The reveal publishes the portrait and sends its sat straight into the vault. The chain shows only a script hash. A P2WSH address alone cannot prove PQSB was used.'],
 ['3 · Transfer','Chosen payment|Local puzzle|One-time witness','Your computer searches for a transaction that fits the script’s constraints, then reveals selected secrets with the script. Changing the destination changes the challenge. Never create a second spend from the same vault.'],
 ['4 · Verify','Old script exposed|Same inscription ID|Fresh vault','Nodes validate the spend. Anyone can compare the revealed script with the old hash and inspect its PQSB rules. An Ordinals indexer follows the sat to its new output. The recipient’s script stays hidden.']
])
document.querySelectorAll('a[href^="#"]').forEach(a=>a.onclick=e=>{e.preventDefault();$(a.hash.slice(1)).scrollIntoView({behavior:still.matches?'instant':'smooth'})})
const previous=show
show=n=>{previous(n);copyArt.href=original.href;copyArt.download=original.download;copyArt.textContent='SVG #'+pad(n);matched.textContent='';localSVG.value=''}
show(current)
localSVG.onchange=async()=>{
 const f=localSVG.files[0],n=current;if(!f)return
 const digest=async b=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),x=>x.toString(16).padStart(2,'0')).join('')
 const hash=x=>digest(new TextEncoder().encode(JSON.stringify(x)))
 matched.textContent='Checking…'
 try{
 if(f.size>2000000){matched.textContent='No match';return}
 let j=n,h=await hash(['AW/leaf/1',n+1,await digest(await f.arrayBuffer())])
 for(let row of levels.slice(0,-1)){let s=row[j^1]||row[j];h=await hash(['AW/node/1',...(j%2?[s,h]:[h,s])]);j>>=1}
 if(localSVG.files[0]===f)matched.textContent=h==='07e93ae0033b1f6cac63bf0a7bd165bcfd8fec9cccd6e8e7ec506572f50e51b4'?'Match · #'+pad(n):'No match'
 }catch{matched.textContent='Check failed'}
}
