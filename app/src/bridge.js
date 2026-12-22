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

// What the player holds right now. Every change sends the whole picture, so nothing can stay stuck.
const held = new Set();
let stick = null;     // {x, y}, x right and y down, -1 to 1
let sprint = false;   // stays on after a tap until the stick is let go
let onSprint = () => {};
function flush() {
  if (stick) return native.controls(0, 0, stick.x, stick.y, false, sprint);
  const steer = Number(held.has('left')) - Number(held.has('right'));
  const throttle = Number(held.has('accel')) - Number(held.has('brake'));
  native.controls(steer, throttle, 0, 0, throttle < 0, held.has('boost'));
}
/** Returns the function that lets go. */
function hold(action) {
  held.add(action);
  flush();
  return () => { held.delete(action); flush(); };
}
function moveStick(place) {
  stick = place;
  if (!stick) setSprint(false);
  flush();
}
function setSprint(on) {
  sprint = on;
  onSprint(on);
  flush();
}
function toggleSprint() {
  setSprint(!sprint);
}
function watchSprint(listener) {
  onSprint = listener;
  listener(sprint);
  return () => { onSprint = () => {}; };
}
/** Turns the camera by finger travel in dp. */
function look(x, y) {
  native.look(x, y);
}
module.exports = {command, subscribe, hold, moveStick, setSprint, toggleSprint, watchSprint, look};
