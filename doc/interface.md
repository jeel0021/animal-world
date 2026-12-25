# Interface

Our own minimal look, chosen by the author on 2026-12-22. It is made only in the app, in `app/src/ui/`. Kits and other games are for ideas only: never copy their layout, icons or art.

## Look

- **Smoked glass.** Every control is a near-black, see-through shape with a hairline cream edge. The game world stays the hero of the screen.
- **Two shapes.** Circles for game controls, pills for menu choices. Nothing else.
- **One accent.** Marigold appears only on something pressed, chosen or running out. If nothing is active, no colour shows.
- **Line icons.** Cream, 24 × 24, line width 1.8, round ends, one XML vector each in `app/assets/icons/`, listed in `icons.js`. No filled, shiny or coloured icons.
- **Few words.** Game controls have an icon and no text. Menus have an icon and one or two words. No capital-letter headings.
- No gradients, shadows, bevels, borders thicker than 1, or decorative pictures.

Colours and sizes live in `theme.js`. Use `round`, `control`, `pill` and `label` from there. Do not style a button anywhere else.

## Layout

- Left thumb moves: joystick on foot, two steering buttons in a vehicle.
- Sprint is a tap. It stays on, shown in marigold, until the stick is let go.
- Guard appears only near other people. Hold it to block, tap it quickly to jump out of the way.
- Dragging on empty screen in the right 60% turns the camera.
- In the hero picker the two arrows go to the previous and the next hero in the list, and a finger that slides over the hero turns it.
- The eye button at the top switches between third person and first person. Coming back to third person puts the camera behind the hero. The choice is remembered.
- Right thumb acts: the main action is the large circle in the corner, the others sit around it.
- In a vehicle there are three equal pedals side by side: brake, backward, forward. Brake only stops. Backward stops the vehicle first, then drives it backward. No gear lever.
- The status strip sits at the bottom between the thumbs: one slim glass pill with the hero's face and health as ten slanted stripes. It says only what matters now. The health number appears when hurt, and stripes turn marigold at 30% or less. Speed stands inside it in a vehicle. A bird in the air sees speed, height and a thin line for its wing strength. The name of a place shows above it for three seconds on the way in.
- The special move fills up from below until it is ready again. In the air Jump becomes Climb and Fly becomes Land. In the water Attack and Guard are hidden, and only birds keep the special move.
- Rocket heat and the health of a hurt rival stand above it. The camera keeps the vehicle clear of the strip. Show only real values, never a made-up number. It lives in `status.js`.
- Top corners hold only pause, camera and phone. The middle of the screen stays empty.
- Show a control only when it does something. Enter appears near a vehicle, Boost only with a rocket. Everything else goes in the phone.

## Rules

- Smallest control 44, with space between. Keep inside the safe area.
- Every control has an `accessibilityLabel`. The emulator test finds controls by it.
- Fingers are independent: moving, looking and pressing work together, and lifting one never drops another. Android gives all fingers to the view the first one touched, so game controls never use React's own touch events. Make them with `control` from `theme.js`, and `app/src/touch.js` finds what is under each finger. `round` and `pill` are for menus only.
