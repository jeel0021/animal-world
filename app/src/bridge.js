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
let stick = null;  // {id, x, y, moved}, x right and y down, -1 to 1
function flush() {
  if (stick) return native.controls(0, 0, stick.x, stick.y, false, false);
  const down = new Set(held.values());
  const steer = Number(down.has('left')) - Number(down.has('right'));
  const throttle = Number(down.has('accel')) - Number(down.has('brake'));
  native.controls(steer, throttle, -steer, -throttle, throttle < 0, down.has('boost'));
}
function hold(id, action) {
  held.set(id, action);
  flush();
}
function steerStick(id, x, y, moved) {
  if (stick && stick.id !== id) return;
  stick = {id, x, y, moved};
  moved(x, y);
  flush();
}
function dropStick() {
  if (!stick) return;
  const {moved} = stick;
  stick = null;
  moved(0, 0);
}
function release(event) {
  let changed = false;
  for (const touch of event.nativeEvent.changedTouches) {
    if (stick && stick.id === touch.identifier) { dropStick(); changed = true; }
    if (held.delete(touch.identifier)) changed = true;
  }
  if (changed) flush();
}
function clear() {
  dropStick();
  held.clear();
  flush();
}
module.exports = {command, subscribe, hold, steerStick, release, clear};
