import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {parseReferenceHtml} from '../src/lib/catalog.mjs';
const items=JSON.parse(readFileSync(new URL('../src/lib/catalog.snapshot.json',import.meta.url),'utf8'));
test('pinned catalog has all 190 distinct references',()=>{
assert.equal(items.length,190);
assert.equal(new Set(items.map(x=>x.num)).size,190);
assert.equal(new Set(items.map(x=>x.thumb)).size,190);
const counts={};for(const x of items){counts[x.cat]=(counts[x.cat]||0)+1;assert.ok(x.title&&x.by&&x.href&&x.thumb);assert.equal(x.rights,'reference-only');}
assert.deepEqual(counts,{mex:59,vintage:24,photo:41,elegant:26,boards:14,canva:26});
});
test('pinned URLs satisfy existing catalog parser',()=>{
const raw=items.map(x=>({...x,src:x.source}));
assert.equal(parseReferenceHtml('const ITEMS='+JSON.stringify(raw)+'; const CATS={}').length,190);
});
