export function validateAddress(address,hrp='bc'){
 if(typeof address!=='string'||address!==address.toLowerCase()||!['bc','tb'].includes(hrp)||!new RegExp('^'+hrp+'1[qp][023456789acdefghjklmnpqrstuvwxyz]{38,86}$').test(address))throw Error('Enter a lowercase Bitcoin mainnet native SegWit or Taproot address.');
 const chars='qpzry9x8gf2tvdw0s3jn54khce6mua7l',values=[...address.slice(3)].map(c=>chars.indexOf(c));
 let check=1;for(const value of [...[...hrp].map(c=>c.charCodeAt(0)>>>5),0,...[...hrp].map(c=>c.charCodeAt(0)&31),...values]){const top=check>>>25;check=(((check&0x1ffffff)<<5)^value)>>>0;[0x3b6a57b2,0x26508e6d,0x1ea119fa,0x3d4233dd,0x2a1462b3].forEach((g,b)=>{if((top>>>b)&1)check=(check^g)>>>0;});}
 const version=values[0];if(check!==(version===0?1:0x2bc830a3))throw Error('Address checksum failed. Check the full address.');
 let acc=0,bits=0;const program=[];for(const value of values.slice(1,-6)){acc=(acc<<5)|value;bits+=5;while(bits>=8){bits-=8;program.push((acc>>>bits)&255);}}
 if(bits>=5||((acc<<(8-bits))&255)||(version===0?![20,32].includes(program.length):version!==1||program.length!==32))throw Error('Unsupported witness program.');
 return address;
}
export function sats(value){if(!Number.isSafeInteger(value)||value<0||value>2100000000000000)throw Error('Invalid amount returned by indexer.');return value;}
export function balances(data){const a=data.chain_stats,b=data.mempool_stats;const confirmed=sats(a.funded_txo_sum)-sats(a.spent_txo_sum),pending=sats(b.funded_txo_sum)-sats(b.spent_txo_sum);if(confirmed<0||confirmed+pending<0)throw Error('Inconsistent indexer balance.');return {confirmed,pending};}
export const btc=value=>(value/100000000).toLocaleString('en-US',{minimumFractionDigits:8,maximumFractionDigits:8});
