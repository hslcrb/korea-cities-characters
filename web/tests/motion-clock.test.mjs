import assert from 'node:assert/strict';
import test from 'node:test';
import {createMotionClock} from '../src/motion-clock.js';

function fake(onFrame) {
    let id = 0;
    const queue = new Map();
    const clock = createMotionClock(cb => (queue.set(++id, cb), id), id => queue.delete(id), onFrame);
    function frame(time) {
        const active = [...queue.values()];
        queue.clear();
        assert.equal(active.length, 1);
        active[0](time);
    }
    return {clock, frame, queue};
}
test('60 Hz and 120 Hz advance by the same simulated second', () => {
    for (const hz of [60, 120]) {
        let seconds = 0;
        const r = fake(delta => (seconds += delta, true));
        r.clock.wake();
        r.clock.wake();
        for (let i = 0; i <= hz; i++) r.frame(1000 * i / hz);
        assert.ok(Math.abs(seconds - 1) < 0.000001);
    }
});
test('page switch drops queued frame, resumed clock starts at zero', () => {
    const spent = [];
    const r = fake(delta => (spent.push(delta), true));
    r.clock.wake();
    r.frame(1);
    const pendingOldFrame = [...r.queue.values()][0];
    r.clock.stop();
    r.clock.wake();
    pendingOldFrame(5000);
    r.frame(5000);
    r.frame(5016);
    r.frame(15000);
    assert.deepEqual(spent, [0, 0, .016, .05]);
});
