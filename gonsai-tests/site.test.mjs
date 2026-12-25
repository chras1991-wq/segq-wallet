import test from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import status from '../web/api/gonsai-status.js';
import retired from '../web/api/wallet-bitcoin.js';
function call(handler){const r={setHeader(){},end(body){this.body=JSON.parse(body)}};handler({},r);return r;}
test('Published status accurately describes unfinished wallet',()=>{const r=call(status);assert.equal(r.statusCode,200);assert.equal(r.body.project,'Gonsai');assert.equal(r.body.bonsaiActive,false);assert.equal(r.body.bitcoinBroadcast,false);assert.equal(r.body.pqsbBitcoinSpending,'not-integrated');assert.equal(r.body.token.plannedTotalTokens,'21000000');assert.equal(r.body.token.displayTicker,'GONSAI');});
test('Ordinary Bitcoin operations stay retired',()=>assert.equal(call(retired).statusCode,410));
test('Active pages have no Bonsai runtime or traditional wallet connection',async()=>{for(const file of ['index.html','wallet-app/index.html']){const html=await readFile(new URL('../web/public/'+file,import.meta.url),'utf8');assert.match(html,/Gonsai/);assert.doesNotMatch(html,/bonsai-worker|bonsai-profile.js|bonsai.wasm|connectWallet/);assert.match(html,/gonsai.css/);}});
