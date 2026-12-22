// Finds the control under each finger by itself. Android gives every finger of one gesture to the view the
// first finger landed on, so React's own touch events cannot tell which button a second finger pressed.
const React = require('react');

const controls = new Set();   // {ref, start}
const fingers = new Map();    // finger id -> {move, end} of the control it landed on

/** start(touch, box) runs when a finger lands on the control and returns {move, end}, both optional. */
function useTouch(start) {
  const control = React.useRef({ref:{current:null}}).current;
  control.start = start;
  React.useEffect(() => {
    controls.add(control);
    return () => controls.delete(control);
  }, []);
  return control.ref;
}
const SLOP = 5;
function under(touch) {
  for (const control of controls) {
    const box = control.ref.current && control.ref.current.getBoundingClientRect();
    if (!box) continue;
    const x = touch.pageX - box.x - box.width / 2, y = touch.pageY - box.y - box.height / 2;
    if (Math.hypot(x, y) <= box.width / 2 + SLOP) return {control, box};
  }
}

/** Handlers for the one view that covers the screen. empty(touch) is called when no control was hit. */
function screenTouch(empty) {
  const lift = ({nativeEvent}) => {
    for (const {identifier} of nativeEvent.changedTouches) {
      const finger = fingers.get(identifier);
      fingers.delete(identifier);
      if (finger && finger.end) finger.end();
    }
  };
  return {
    onTouchStart:({nativeEvent}) => {
      for (const touch of nativeEvent.changedTouches) {
        if (fingers.has(touch.identifier)) continue;
        const hit = under(touch);
        const finger = hit ? hit.control.start(touch, hit.box) : empty(touch);
        fingers.set(touch.identifier, finger || {});
      }
    },
    onTouchMove:({nativeEvent}) => {
      for (const touch of nativeEvent.changedTouches) {
        const finger = fingers.get(touch.identifier);
        if (finger && finger.move) finger.move(touch);
      }
    },
    onTouchEnd:lift,
    onTouchCancel:liftAll,
  };
}
function liftAll() {
  const open = [...fingers.values()];
  fingers.clear();
  for (const finger of open) if (finger.end) finger.end();
}
module.exports = {useTouch, screenTouch, liftAll};
