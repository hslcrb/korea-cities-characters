import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';
import test from 'node:test';
import {createMotionClock} from '../src/motion-clock.js';
import {resolveRoute} from '../src/route-state.js';

const code = readFileSync(new URL('../src/viewer.js', import.meta.url), 'utf8')
    .replace(/^import .*\n/gm, '').replace('export function validateGlb', 'function validateGlb');

test('WebGL unavailable: a city can open, but its canvas and controls stay hidden and no model is fetched', async () => {
    const elements = new Map();
    const callbacks = new Map();
    const location = {hash: '#suwon'};
    let modelRequests = 0;
    function element(id) {
        if (!elements.has(id)) elements.set(id, {
            hidden: false, textContent: '', dataset: {},
            addEventListener() {},
        });
        return elements.get(id);
    }
    vm.runInNewContext(code, {
        createMotionClock, resolveRoute, requestAnimationFrame() {throw Error('must not animate');}, cancelAnimationFrame() {},
        T: {WebGLRenderer: class {constructor() {throw Error('no WebGL2');}}},
        document: {getElementById: element},
        matchMedia: () => ({matches: false, addEventListener() {}}),
        addEventListener: (name, listener) => callbacks.set(name, listener),
        fetch() {modelRequests++; throw Error('must not load');},
        location,
    });
    assert.equal(element('city-title').textContent, '수원 · 수원이');
    assert.equal(element('viewport').hidden, true);
    assert.equal(element('reset').hidden, true);
    assert.equal(element('motions').hidden, true);
    location.hash='#suwon-expressions';
    await callbacks.get('hashchange')();
    assert.equal(element('suwon-modes').hidden, true);
    assert.match(element('state').value, /3D를 표시할 수 없어요/);
    location.hash = '#goyang';
    await callbacks.get('hashchange')();
    assert.equal(element('city-title').textContent, '고양 · 고양고양이');
    location.hash = '';
    await callbacks.get('hashchange')();
    assert.equal(element('cities').hidden, false);
    assert.equal(element('studio').hidden, true);
    assert.equal(modelRequests, 0);
});
