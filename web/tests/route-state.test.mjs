import assert from 'node:assert/strict';
import test from 'node:test';
import {resolveRoute} from '../src/route-state.js';

test('the legacy Suwon URL opens the original asset and expression is opt-in',()=>{
 assert.deepEqual(resolveRoute('#suwon'),{city:'suwon',asset:'suwon',expressions:false});
 assert.deepEqual(resolveRoute('#suwon-expressions'),{city:'suwon',asset:'suwon-expressions',expressions:true});
 assert.deepEqual(resolveRoute('#goyang'),{city:'goyang',asset:'goyang',expressions:false});
});
test('unknown fragments and prototypes cannot select a model path',()=>{
 for(const invalid of ['','#','#../goyang','#constructor','#toString','#suwon%2Dexpressions']) assert.equal(resolveRoute(invalid),null);
});
