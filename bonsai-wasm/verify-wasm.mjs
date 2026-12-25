import fs from 'node:fs';import assert from 'node:assert/strict';
const path=process.argv[2];if(!path)throw Error('Pass the compiled WASM path.');
const {instance}=await WebAssembly.instantiate(fs.readFileSync(path),{}),api=instance.exports;
assert.equal(api.public_key_len(),40);assert.equal(api.reference_self_test(),1);
function derive(offset){const input=new Uint8Array(60);input.fill(offset,0,40);input.fill(offset+2,40);const inputPtr=api.input_ptr();new Uint8Array(api.memory.buffer,inputPtr,60).set(input);assert.equal(api.derive_public_key(),1);const outputPtr=api.output_ptr();const pk=new Uint8Array(api.memory.buffer,outputPtr,40).slice();assert.deepEqual(new Uint8Array(api.memory.buffer,api.input_ptr(),60),new Uint8Array(60));api.clear_buffers();assert.deepEqual(new Uint8Array(api.memory.buffer,api.output_ptr(),40),new Uint8Array(40));return pk;}
const first=derive(1),repeat=derive(1),different=derive(4);assert.deepEqual(first,repeat);assert.notDeepEqual(first,different);
console.log('Bonsai WASM reference vector, deterministic key generation, independent inputs and buffer clearing passed.');

