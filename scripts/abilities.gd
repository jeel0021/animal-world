extends RefCounted
## What each animal does better or worse than the others, after its real model.
## run, jump and power multiply the common value. grit is what a body takes before it falls, climb the metres its hands reach.
## move is the special move on the button beside Jump, see scripts/special.gd.

const COMMON := {"run": 1.0, "jump": 1.0, "power": 1.0, "grit": 5.0, "climb": 2.35, "move": "Roar", "finisher": "kick"}
const ANIMALS := {
	"Tiger": {"run": 1.05, "jump": 1.1, "power": 1.2, "grit": 5.5, "move": "Roar", "finisher": "claw_left", "alternate": "claw_right"},
	"Tigress": {"run": 1.12, "jump": 1.15, "power": 1.05, "move": "Pounce", "finisher": "claw_left", "alternate": "claw_right"},
	"Bear": {"run": 0.94, "jump": 0.9, "power": 1.35, "grit": 6.5, "move": "Slam", "finisher": "claw_left", "alternate": "claw_right"},
	"SheBear": {"run": 0.97, "jump": 0.92, "power": 1.25, "grit": 6.0, "move": "Slam", "finisher": "claw_left", "alternate": "claw_right"},
	"Stag": {"run": 1.08, "jump": 1.25, "move": "Charge", "finisher": "headbutt"},
	"Doe": {"run": 1.18, "jump": 1.35, "power": 0.85, "grit": 4.5, "move": "Leap", "finisher": "back_kick"},
	"Lion": {"jump": 1.05, "power": 1.2, "grit": 6.0, "move": "Roar", "finisher": "claw_left", "alternate": "claw_right"},
	"Lioness": {"run": 1.15, "jump": 1.15, "power": 1.1, "move": "Pounce", "finisher": "claw_left", "alternate": "claw_right"},
	"Wolf": {"run": 1.1, "jump": 1.05, "power": 1.05, "move": "Pounce", "finisher": "claw_left", "alternate": "claw_right"},
	"Fox": {"run": 1.1, "jump": 1.2, "power": 0.85, "grit": 4.5, "move": "Leap", "finisher": "back_kick", "alternate": "tail_sweep"},
	"Goat": {"jump": 1.3, "climb": 2.9, "move": "Charge", "finisher": "headbutt"},
	"Buffalo": {"run": 0.94, "jump": 0.85, "power": 1.35, "grit": 7.0, "move": "Charge", "finisher": "headbutt"},
	"Langur": {"run": 1.05, "jump": 1.4, "power": 0.85, "grit": 4.5, "climb": 2.9, "move": "Leap", "finisher": "tail_sweep", "alternate": "spin_kick"},
	"Rhino": {"run": 0.92, "jump": 0.8, "power": 1.5, "grit": 7.5, "move": "Charge", "finisher": "headbutt"},
	"Eagle": {"move": "Fly", "finisher": "wing_slap", "cruise": 18.0, "beat": 0.8, "glide": 5.0, "launch": 6.0},
	"Parrot": {"move": "Fly", "finisher": "wing_slap", "cruise": 17.0, "beat": 1.7, "glide": 2.0, "launch": 6.0},
	"Peacock": {"move": "Fly", "finisher": "wing_slap", "cruise": 15.0, "beat": 1.1, "glide": 1.4, "launch": 8.0, "wave": "fan_show"},
	"Peahen": {"cruise": 16.0, "beat": 1.15, "glide": 1.8, "launch": 7.0, "jump": 1.1, "power": 0.85, "grit": 4.5, "move": "Fly", "finisher": "wing_slap"},
	"Macaque": {"run": 1.08, "jump": 1.3, "power": 0.85, "grit": 4.5, "climb": 2.9, "move": "Leap", "finisher": "tail_sweep", "alternate": "spin_kick"},
	"Nilgai": {"run": 1.15, "jump": 1.2, "move": "Charge", "finisher": "headbutt", "alternate": "back_kick"},
	"BuffaloCow": {"run": 0.95, "jump": 0.9, "power": 1.3, "grit": 6.5, "move": "Charge", "finisher": "headbutt"},
	"SheGoat": {"run": 1.05, "jump": 1.35, "climb": 2.9, "move": "Charge", "finisher": "headbutt"},
	"LangurNurse": {"run": 1.08, "jump": 1.4, "power": 0.85, "grit": 4.5, "climb": 2.9, "move": "Leap", "finisher": "tail_sweep", "alternate": "spin_kick"},
	"SheWolf": {"run": 1.15, "jump": 1.1, "power": 1.0, "move": "Pounce", "finisher": "claw_left", "alternate": "claw_right"},
}


## Clothes and colours change nothing: TigerKurta has the gifts of Tiger.
static func of(who: String) -> Dictionary:
	var best := ""
	for animal: String in ANIMALS:
		if who.begins_with(animal) and animal.length() > best.length():
			best = animal
	return COMMON.merged(ANIMALS.get(best, {}), true)
