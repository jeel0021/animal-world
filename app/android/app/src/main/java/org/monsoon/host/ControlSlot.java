package org.monsoon.host;

import java.util.concurrent.atomic.AtomicLong;

/** Four signed 10-bit axes and two flags. A negative word blocks writes while paused. */
final class ControlSlot {
    private final AtomicLong word = new AtomicLong(-1);

    private static long axis(double input) {
        return Math.round(Math.max(-1, Math.min(1, input)) * 511) & 1023L;
    }

    void resume() { word.set(0); }
    void pause() { word.set(-1); }
    long read() { return Math.max(0, word.get()); }
    void clear() { write(0, 0, 0, 0, false, false); }

    void write(double steer, double throttle, double x, double y, boolean brake, boolean boost) {
        long value = axis(steer) | axis(throttle) << 10 | axis(x) << 20 | axis(y) << 30
                | (brake ? 1L << 40 : 0) | (boost ? 1L << 41 : 0);
        long prior;
        do {
            prior = word.get();
            if (prior < 0) return;
        } while (!word.compareAndSet(prior, value));
    }
}
