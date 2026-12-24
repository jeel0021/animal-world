package org.monsoon.host;

import java.nio.charset.StandardCharsets;

/** Reads Android's binary note of an engine crash (tombstone.proto) and keeps the signal and the thread that crashed. */
final class CrashNote {
    private final byte[] data;
    private final int end;
    private int at, field, from, to;   // the field read last, and its bytes
    private long number;

    private CrashNote(byte[] data, int from, int to) { this.data = data; at = from; end = to; }

    static String read(byte[] data) {
        try { return new CrashNote(data, 0, data.length).tombstone(); }
        catch (RuntimeException error) { return "crash note not readable: " + error; }
    }

    private CrashNote inside() { return new CrashNote(data, from, to); }
    private String text() { return new String(data, from, to - from, StandardCharsets.UTF_8); }

    private long varint() {
        long value = 0;
        for (int shift = 0; shift < 64; shift += 7) {
            byte b = data[at++];
            value |= (long) (b & 127) << shift;
            if (b >= 0) break;
        }
        return value;
    }

    private boolean next() {
        if (at >= end) return false;
        int tag = (int) varint();
        field = tag >>> 3;
        switch (tag & 7) {
            case 0: number = varint(); break;
            case 1: at += 8; break;
            case 5: at += 4; break;
            case 2: int size = (int) varint(); from = at; at += size; to = at; break;
            default: throw new IllegalStateException("tag " + tag);
        }
        return true;
    }

    private String tombstone() {
        long crashed = -1;
        StringBuilder out = new StringBuilder();
        CrashNote threads = new CrashNote(data, 0, end);
        while (next()) {
            if (field == 6) crashed = number;
            else if (field == 10) out.append(inside().signal()).append('\n');
            else if (field == 14) out.append("abort: ").append(text()).append('\n');
            else if (field == 15) {
                CrashNote cause = inside();
                while (cause.next()) if (cause.field == 1) out.append("cause: ").append(cause.text()).append('\n');
            }
        }
        while (threads.next()) {
            if (threads.field != 16) continue;
            CrashNote pair = threads.inside(), thread = null;
            long id = -1;
            while (pair.next()) {
                if (pair.field == 1) id = pair.number;
                else if (pair.field == 2) thread = pair.inside();
            }
            if (id == crashed && thread != null) out.append(thread.thread());
        }
        return out.toString();
    }

    private String signal() {
        String name = "", code = "", place = "";
        while (next()) {
            if (field == 2) name = text();
            else if (field == 4) code = text();
            else if (field == 9) place = " at 0x" + Long.toHexString(number);
        }
        return name + " " + code + place;
    }

    private String thread() {
        StringBuilder out = new StringBuilder();
        while (next()) {
            if (field == 2) out.append("thread ").append(text()).append('\n');
            else if (field == 4) out.append(inside().frame()).append('\n');
        }
        return out.toString();
    }

    private String frame() {
        String name = "", file = "", build = "";
        long place = 0;
        while (next()) {
            if (field == 1) place = number;
            else if (field == 4) name = " " + text();
            else if (field == 6) file = text().substring(text().lastIndexOf('/') + 1);
            else if (field == 8) build = " " + text().substring(0, Math.min(8, text().length()));
        }
        return "0x" + Long.toHexString(place) + " " + file + name + build;
    }
}
