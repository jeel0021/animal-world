package org.monsoon.host;

import java.util.concurrent.atomic.AtomicLong;

/** Four signed 10-bit axes and three flags: guard/brake, sprint/boost and held jump. A negative word blocks writes while paused. */
final class ControlSlot {
    private final AtomicLong word = new AtomicLong(-1);

    private double lookX, lookY;

    private static long axis(double input) {
        return Math.round(Math.max(-1, Math.min(1, input)) * 511) & 1023L;
    }

    void resume() { word.set(0); }
    void pause() { word.set(-1); }
    long read() { return Math.max(0, word.get()); }
    void clear() { write(0, 0, 0, 0, false, false, false); takeLook(); }

    /** Adds up finger travel in dp until the game takes it, so no movement is lost between frames. */
    synchronized void look(double x, double y) {
        if (word.get() < 0) return;
        lookX += x;
        lookY += y;
    }

    /** Two signed 16-bit counts of 1/16 dp. */
    synchronized long takeLook() {
        long value = count(lookX) | count(lookY) << 16;
        lookX = lookY = 0;
        return value;
    }

    private static long count(double dp) {
        return Math.round(Math.max(-2000, Math.min(2000, dp)) * 16) & 0xFFFFL;
    }

    void write(double steer, double throttle, double x, double y, boolean guard, boolean boost, boolean jump) {
        long value = axis(steer) | axis(throttle) << 10 | axis(x) << 20 | axis(y) << 30
                | (guard ? 1L << 40 : 0) | (boost ? 1L << 41 : 0) | (jump ? 1L << 42 : 0);
        long prior;
        do {
            prior = word.get();
            if (prior < 0) return;
        } while (!word.compareAndSet(prior, value));
    }
}
