import {openSync, readSync, closeSync} from 'node:fs';
import {validate, parseNativeReceiptJson} from './native_connector_receipt.mjs';

const isDigest = /^[a-f0-9]{64}$/;
const cap = 48000;
function readJson(path) {
  const fd = openSync(path,'r');
  try{
    const buffer=Buffer.alloc(cap+1);
    let n=0;
    while(n<=cap){
      const read=readSync(fd,buffer,n,buffer.length-n,null);
      if(!read) break;
      n+=read;
    }
    if(n>cap) throw Error('oversize');
    return parseNativeReceiptJson(buffer.subarray(0,n).toString('utf8'));
  } finally {closeSync(fd);}
}
function run(args) {
  if(args.length!==2) return ['usage: node scripts/check_native_connector_receipt.mjs redacted-receipt.json independent-artifact-pins.json',2];
  let receipt,pins;
  try{receipt=readJson(args[0]);pins=readJson(args[1]);}
  catch{return ['unreadable_or_invalid_json',2];}
  if(!pins||typeof pins!=='object'||Array.isArray(pins)||Object.keys(pins).length!==2||
     typeof pins.expectedDigest!=='string'||!isDigest.test(pins.expectedDigest)||
     typeof pins.artifactExpiresAt!=='string') return ['invalid_independent_pins',2];
  if(receipt?.expectedDigest!==pins.expectedDigest) return ['public_result_differs_from_independent_pin',1];
  const result=validate(receipt,pins.artifactExpiresAt);
  return [result,result==='structure_valid_review_source_evidence'?0:1];
}
const [message, exitCode]=run(process.argv.slice(2));
console.log(message);
process.exitCode=exitCode;
