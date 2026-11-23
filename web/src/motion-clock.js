// SPDX-License-Identifier: MIT
// Refresh-rate independent animation; at most one callback can be queued.
export function createMotionClock(schedule, cancel, advance) {
    let pending = null;
    let last = null;
    let version = 0;
    function queue(run) {
        pending = schedule((now) => {
            if (run !== version) return;
            pending = null;
            const delta = last === null ? 0 : Math.min(0.05, Math.max(0, (now - last) / 1000));
            last = now;
            if (advance(delta) && run === version && pending === null) queue(run);
            else if (run === version && pending === null) last = null;
        });
    }
    return {
        wake() { if (pending === null) queue(version); },
        stop() {
            version++;
            if (pending !== null) cancel(pending);
            pending = last = null;
        },
    };
}
