const {NativeModules, DeviceEventEmitter} = require('react-native');
const native = NativeModules.JungleCityBridge;

function command(action, value) {
  native.command(JSON.stringify({action, value}));
}

function subscribe(handlers) {
  const listeners = Object.entries(handlers).map(([name, handler]) =>
    DeviceEventEmitter.addListener('JC_' + name, raw => handler(JSON.parse(raw))));
  native.subscribe();
  return () => listeners.forEach(listener => listener.remove());
}

// Keep independent fingers active when another pedal or arrow is released.
const held = new Map();
function flush() {
  const down = new Set(held.values());
  const steer = Number(down.has('left')) - Number(down.has('right'));
  const throttle = Number(down.has('accel')) - Number(down.has('brake'));
  native.controls(steer, throttle, -steer, -throttle, throttle < 0, down.has('boost'));
}
function hold(id, action) {
  held.set(id, action);
  flush();
}
function release(event) {
  let changed = false;
  for (const touch of event.nativeEvent.changedTouches) {
    if (held.delete(touch.identifier)) changed = true;
  }
  if (changed) flush();
}
function clear() {
  held.clear();
  flush();
}
module.exports = {command, subscribe, hold, release, clear};
