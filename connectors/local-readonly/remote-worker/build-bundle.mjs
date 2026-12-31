import assert from 'node:assert/strict';
import {readFileSync,writeFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {fileURLToPath} from 'node:url';
import {build,version} from './build-tools/node_modules/esbuild/lib/main.js';
assert.equal(version,'0.28.2');
assert.equal(process.env.ESBUILD_BINARY_PATH,undefined,'ESBUILD_BINARY_PATH override is prohibited');
const bytes=readFileSync(new URL('./PROTOCOL.md',import.meta.url));
assert.equal(createHash('sha1').update('blob '+bytes.length+'\0').update(bytes).digest('hex'),'08697c90785bd3b85139c776a533bc66d3921cc5');
const result=await build({
  absWorkingDir:fileURLToPath(new URL('.',import.meta.url)),
  entryPoints:['worker.ts'],outfile:'worker.mjs',bundle:true,platform:'browser',format:'esm',
  conditions:['worker'],loader:{'.md':'text'},target:'es2022',minify:true,legalComments:'inline',
  write:false,metafile:true
});
assert.equal(result.outputFiles.length,1);
const [output]=Object.values(result.metafile.outputs);
assert.deepEqual(output.imports,[]);
assert.deepEqual([...output.exports].sort(),['default','sourceCommitBlob']);
const bundle=result.outputFiles[0].contents;
writeFileSync(new URL('./worker.mjs',import.meta.url),bundle,{flag:'wx'});
console.log(JSON.stringify({sha256:createHash('sha256').update(bundle).digest('hex'),bytes:bundle.length,bundler:version,externalImports:0}));
