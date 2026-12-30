# Interface

Our own minimal look, chosen by the author on 2026-12-22. It is made only in the app, in `app/src/ui/`. Kits and other games are for ideas only: never copy their layout or art. Icons are drawn with react-native-svg.

## Look

- **Smoked glass.** Every control is a near-black, see-through shape with a hairline cream edge. The game world stays the hero of the screen.
- **Shapes.** Circles for game controls, plain words for menus, pills only for compact actions inside pickers such as missions.
- **One accent.** Marigold appears only on something pressed, chosen or running out. If nothing is active, no colour shows.
- **Solid icons.** By the author's choice on 2026-12-29 every icon is one filled cream shape from a free set, in `app/src/ui/icons.js`, about 54 % of its button. No Android XML drawables, no coloured or shiny icons. Font Awesome and game-icons.net ask for credit, which is on the Settings screen.
- **Every menu** is words on a dark side of the picture, with no boxes (`app/src/ui/list.js`): main menu, pause, phone and settings. The phone shows its groups in one column and the open group in a second, so the game stays in view.
- **Main menu.** A clean shot captured from the actual game fills the screen, with a dark left side for the title and three lines of words under it, with no box: the likeliest one is marigold. The loading screen is the same picture with a tip and a thin line. There are two pictures, both the author's: the tiger hero before the city at sunset is the icon on the phone, and the gold lettering ANIMAL WORLD JUNGLE CITY is the logo inside the app, on the menu and the loading screen. Add no other logo. Up at once, while the game loads behind it: New game, Load game, Settings. A choice made during loading waits for the game. Settings opens after loading. Two Backs within two seconds open our own question before leaving. Short screens (under 380 dp high) use the tighter layout.
- **Few words.** Game controls have an icon and no text. Menus have an icon and one or two words. No capital-letter headings.
- No shadows, bevels, borders thicker than 1, or decorative pictures. A fading dark scrim sits behind the hero picker text.

Colours and sizes live in `theme.js`. Use `round`, `control`, `pill` and `label` from there. Do not style a button anywhere else.

## Layout

- Left thumb moves: joystick on foot, two steering buttons in a vehicle.
- Sprint is a tap. It stays on, shown in marigold, until the stick is let go.
- Guard appears only near other people. Hold it to block, tap it quickly to jump out of the way.
- Dragging on empty screen in the right 60% turns the camera.
- The hero picker keeps the 3D turntable on the left and uses compact portrait lines, word filters, role and stats, clothes and colour swatches, and a marigold Play line on a fading dark scrim. The arrows go to the previous and next hero in the list; dragging over the hero turns it.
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
