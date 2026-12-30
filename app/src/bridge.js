const {NativeModules, DeviceEventEmitter} = require('react-native');
const native = NativeModules.JungleCityBridge;
let sequence = 0;
let onCommand = () => {};

function command(action, value) {
  const seq = ++sequence;
  // The synchronous native call only enqueues; Godot still owns every game mutation.
  native.command(JSON.stringify({action, value, seq}));
  onCommand(action, value, seq);
}
function watchCommands(listener) {
  onCommand = listener;
  return () => { if (onCommand === listener) onCommand = () => {}; };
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
  const guard = held.has('guard') || held.has('brake');   // one flag: guard on foot, brake in a vehicle
  if (stick) return native.controls(0, 0, stick.x, stick.y, guard, sprint, held.has('jump'));
  const steer = Number(held.has('left')) - Number(held.has('right'));
  const throttle = Number(held.has('accel')) - Number(held.has('back'));
  native.controls(steer, throttle, 0, 0, guard, held.has('boost'), held.has('jump'));
}
/** Returns the function that lets go. */
function hold(action) {
  held.add(action);
  flush();
  return () => { held.delete(action); flush(); };
}
/** Hold to block. A quick tap jumps out of the way instead. */
function guard() {
  const since = Date.now(), lift = hold('guard');
  return () => { lift(); if (Date.now() - since < 220) command('dodge'); };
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
/** Opens the phone's share sheet with the reasons the game closed. */
function report() {
  native.shareReport();
}
module.exports = {report, command, subscribe, watchCommands, hold, guard, moveStick, setSprint, toggleSprint, watchSprint, look};
