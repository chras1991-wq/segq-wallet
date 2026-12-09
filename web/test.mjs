import test from 'node:test';
import assert from 'node:assert/strict';
import {validateAddress,balances} from './public/wallet-app/core.js';
import {collectAssets} from './api/wallet-assets.js';
const address='bc1qrp33g0q5c5txsp9arysrx4k6zdkfs4nce4xj0gdcccefvpysxf3qccfmv3',inscription='a'.repeat(64)+'i0',txid='b'.repeat(64);
test('published P2WSH vector accepted, checksum and network mutations rejected',()=>{assert.equal(validateAddress(address),address);for(const bad of [address.slice(0,-1)+'q',address.toUpperCase(),address.replace('bc','tb'),'xpub123','abandon abandon abandon'])assert.throws(()=>validateAddress(bad));});
test('balances reject malformed and inconsistent amounts',()=>{assert.deepEqual(balances({chain_stats:{funded_txo_sum:100,spent_txo_sum:30},mempool_stats:{funded_txo_sum:0,spent_txo_sum:20}}),{confirmed:70,pending:-20});assert.throws(()=>balances({chain_stats:{funded_txo_sum:true,spent_txo_sum:0},mempool_stats:{funded_txo_sum:0,spent_txo_sum:0}}));});
function reader(overrides={}){return async url=>{if(url.endsWith('/editions'))return overrides.registry??{records:[{id:1,inscription}]};if(url.includes('/address/'))return overrides.holdings??{inscriptions:[inscription]};if(url.includes('/inscription/'))return {address,satpoint:txid+':0:0'};if(url.includes('/outspend/'))return {spent:overrides.spent??false};return {status:{confirmed:true},vout:[{scriptpubkey_address:address,value:1000}]};};}
test('asset requires matching registry, ord owner, confirmed unspent output',async()=>{assert.equal((await collectAssets(address,reader())).length,1);await assert.rejects(collectAssets(address,reader({spent:true})));});
test('reservations do not become owned inscriptions',async()=>assert.deepEqual(await collectAssets(address,reader({registry:{records:[{id:1,inscription:null,state:'reserved'}]}})),[]));
test('incomplete holdings and duplicate registry fail closed',async()=>{await assert.rejects(collectAssets(address,reader({holdings:{inscriptions:[inscription],more:true}})));await assert.rejects(collectAssets(address,reader({registry:{records:[{id:1,inscription},{id:2,inscription}]}})));});

