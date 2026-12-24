extends RefCounted
## Course samples are indices along the named island road, about four metres apart.
## A step gives its kind, instruction, last sample, seconds, requirement and count.
const Abilities := preload("res://scripts/abilities.gd")
const ROLES := {
	"Peacock": "Festival dancer",
	"Parrot": "Radio reporter",
	"Eagle": "Hill rescue scout",
	"Tiger": "Old City fixer", "Tigress": "Courier", "Bear": "Bodyguard",
	"SheBear": "Boxing teacher", "Stag": "Forest guard", "Doe": "News photographer",
	"Lion": "Police officer", "Lioness": "Detective", "Wolf": "Garage racer",
	"Fox": "Market trader", "Goat": "Postmaster", "Buffalo": "Farmer and tractor driver",
	"Langur": "Rooftop runner", "Rhino": "Port worker", "Peahen": "Shop owner",
	"Macaque": "Street seller", "Nilgai": "Hill farmer", "*": "Island jobs",
}
const ROADS := {
	"Market": "west_east", "Old City": "old_city_north", "South gate": "old_city_south",
	"Main road": "north_south", "Stadium": "city_5", "Port Bandar": "port_road",
	"Farmland": "farm_south", "North fields": "farm_north", "Beach island": "beach_road",
	"Hill fort": "fort_road", "Suryanagar": "city_1", "City shops": "city_2",
	"Industrial area": "industry_1", "Airport": "terminal_access", "Runway": "runway",
	"Southern islands": "south_bridge", "Lighthouse": "south_bridge",
	"Jungle reserve": "ring", "Lake": "ring", "Fishing village": "ring",
	"Wetlands": "ring", "Pahadi Hills": "ring", "Stunt square": "park",
}
const Park := preload("res://world/stunt_park.gd")
const JOBS := [
	["Tiger","Loose ends","Find the missing awning ties before the stalls open.","Market",143,180,[
		["gift","to open the market",146,30],["talk","Ask the cloth trader",151,30],["collect","Pick up the ties",186,55,"",3],["deliver","Take ties to the stall",214,45,"parcel"]]],
	["Tiger","One more round","Help two neighbours settle the boxing league draw.","Old City",174,210,[
		["go","Reach the street ring",194,40],["fight","Win the friendly bouts",202,105,"",2],["talk","Report the score",222,40]]],
	["Tiger","Last auto","Get the market crew to the west gate.","Market",208,240,[
		["ride","Call Auto and enter here",208,45,"auto_rickshaw"],["deliver","Drive to the west gate",112,75,"auto_rickshaw"]]],
	["Tigress","First edition","Beat the morning rush with the first newspapers.","Main road",286,240,[
		["ride","Call Bike and enter here",286,45,"motorcycle"],["deliver","Ride to the north depot",108,90,"motorcycle"]]],
	["Tigress","Salt air express","Qualify for the coastal courier route.","Beach island",14,300,[
		["ride","Call Bike and enter here",14,45,"motorcycle"],["race","Ride through the gates",184,95,"motorcycle",8]]],
	["Tigress","Final over","Recover the lost tickets and reach the south stand.","Stadium",67,220,[
		["gift","onto the ticket mark",65,30],["collect","Gather the tickets",36,60,"",3],["deliver","Run to the ticket desk",9,40,"parcel"],["talk","Check the guest list",15,25]]],
	["Bear","Out of the crowd","Escort a new player along the stadium road.","Stadium",12,240,[
		["talk","Meet the captain",20,25],["follow","Stay with the player",47,95],["go","Check the team entrance",66,35]]],
	["Bear","Gate duty","Pass the security team sparring test.","Port Bandar",68,260,[
		["gift","the training crate",65,30],["talk","Check in at the quay",53,35],["fight","Win two practice bouts",42,110,"",2],["go","Return to the gate",23,40]]],
	["Bear","Quiet exit","Drive the visiting band away from the crowds.","City shops",104,260,[
		["ride","Call Jeep and enter here",104,45,"jeep"],["deliver","Take the band north",10,70,"jeep"],["talk","Exit and meet the manager",19,30]]],
	["SheBear","Footwork first","Set a pace the junior boxers can copy.","Stadium",7,200,[
		["gift","the practice box",10,30],["race","Run the warm-up on foot",63,80,"foot",5],["talk","Meet the juniors",54,30]]],
	["SheBear","Southpaw class","Teach a counterpunch in two exhibition bouts.","South gate",33,300,[
		["go","Find the outdoor gym",62,45],["fight","Win two sparring bouts",74,110,"",2],["talk","Review the footwork",89,30]]],
	["SheBear","Beach champion","Train on the promenade and face the club champion.","Beach island",87,290,[
		["race","Sprint the promenade",138,65,"foot",4],["fight","Win the exhibition",148,75],["go","Cool down by the sea",166,35]]],
	["Stag","Trail keeper","Recover the windblown trail markers.","Jungle reserve",1317,200,[
		["gift","through the crate",1320,30],["collect","Recover trail markers",1360,75,"",4],["deliver","Bring them to the ranger",1385,45,"parcel"]]],
	["Stag","Early tracks","Walk with the tracker to the forest boundary.","North fields",12,240,[
		["follow","Follow the tracker",39,115],["talk","Compare tracks",56,35],["go","Check the boundary",81,45]]],
	["Stag","Fire watch","Check the ridge before the dry wind rises.","Pahadi Hills",1450,300,[
		["ride","Call Jeep and enter here",1450,45,"jeep"],["race","Check the ridge posts",1587,100,"jeep",6]]],
	["Doe","Front page","Scout three angles for the morning cricket story.","Stadium",8,200,[
		["gift","over the photo mark",11,30],["race","Visit the photo spots",57,80,"foot",3],["talk","Interview the opener",68,35]]],
	["Doe","Crane skyline","Find the dock guide and bring back the film.","Port Bandar",14,260,[
		["follow","Follow the dock guide",36,90],["collect","Pick up the film",51,35],["deliver","Run to the editor",76,45,"parcel"]]],
	["Doe","Storm desk","Get the coastal weather report to the newsroom.","Fishing village",192,290,[
		["talk","Interview the crew",203,30],["ride","Call Bike and enter here",203,45,"motorcycle"],["deliver","Ride to the weather desk",285,65,"motorcycle"]]],
	["Lion","School crossing","Inspect crossings before the school bell.","Old City",15,180,[
		["gift","to signal the crossing",18,30],["talk","Meet the crossing guard",23,25],["race","Walk the crossings",81,90,"foot",4]]],
	["Lion","Harbour watch","Trace a missing manifest with a port worker.","Port Bandar",80,240,[
		["follow","Stay with the witness",55,95],["collect","Find the manifest",40,35],["deliver","Take it to the office",18,40,"parcel"]]],
	["Lion","Clear lane","Test the emergency route across town.","Market",99,310,[
		["ride","Call Jeep and enter here",99,45,"jeep"],["race","Check the clear lanes",325,115,"jeep",8]]],
	["Lioness","Paper trail","Match the receipts to the right trader.","Market",211,220,[
		["gift","onto the clue",208,30],["collect","Gather receipts",182,55,"",3],["talk","Ask the fruit seller",166,30],["deliver","Return the receipts",138,45,"parcel"]]],
	["Lioness","The blue ledger","Follow a lead from the workshops to the loading bay.","Industrial area",9,270,[
		["talk","Question the foreman",19,30],["follow","Follow the witness",44,100],["go","Inspect the loading bay",78,50]]],
	["Lioness","A second key","Get the spare key to the lockup before closing.","Suryanagar",99,260,[
		["talk","Check the key number",88,30],["ride","Call Car and enter here",88,45,"hatchback"],["deliver","Drive to the lockup",12,60,"hatchback"]]],
	["Wolf","Cold start","Bring a repaired car back to the workshop.","Industrial area",10,210,[
		["gift","onto the test pad",13,30],["ride","Call Car and enter here",10,45,"hatchback"],["deliver","Drive to the workshop",91,65,"hatchback"]]],
	["Wolf","Straight line","Test the garage car on a closed runway.","Runway",8,280,[
		["ride","Call Car and enter here",8,45,"hatchback"],["race","Pass the timing gates",171,65,"hatchback",6]]],
	["Wolf","Bend by bend","Prove the new suspension on the hill road.","Hill fort",12,370,[
		["ride","Call Jeep and enter here",12,45,"jeep"],["race","Take the hairpins",216,150,"jeep",12]]],
	["Fox","Fair weights","Return borrowed scales to the market.","Market",123,190,[
		["gift","over the scale box",127,30],["collect","Pick up the weights",157,60,"",3],["deliver","Return the scale set",188,50,"parcel"]]],
	["Fox","Best crates","Walk the row with the produce buyer.","South gate",157,220,[
		["talk","Ask what came in today",149,25],["follow","Follow the buyer",123,100],["talk","Choose the best crates",101,40]]],
	["Fox","Fresh arrivals","Bring fresh produce in before the crowd.","North fields",8,240,[
		["ride","Call Auto and enter here",8,45,"auto_rickshaw"],["deliver","Drive to the east stalls",98,75,"auto_rickshaw"]]],
	["Goat","Return address","Match the lost letters with their street.","Old City",97,180,[
		["gift","through the mail crate",100,30],["collect","Gather the letters",134,65,"",4],["deliver","Reach the post desk",166,50,"parcel"]]],
	["Goat","Island mail","Take the mail across the southern bridge.","Southern islands",9,320,[
		["ride","Call Bike and enter here",9,45,"motorcycle"],["deliver","Ride to the island post",178,95,"motorcycle"]]],
	["Goat","New post road","Learn a new delivery round from a local.","Farmland",11,240,[
		["follow","Stay with the post guide",37,105],["talk","Confirm the address",55,35],["go","Find the last mailbox",82,40]]],
	["Buffalo","Seed bank","Save the seed packets before the rain.","Farmland",15,200,[
		["gift","through the empty crate",18,30],["collect","Gather the seed packets",57,65,"",4],["deliver","Return to the seed bank",29,45,"parcel"]]],
	["Buffalo","Tractor spares","Bring a new belt to the broken tractor.","North fields",96,240,[
		["talk","Ask about the belt",86,25],["ride","Call Jeep and enter here",86,45,"jeep"],["deliver","Drive to the tractor crew",9,65,"jeep"]]],
	["Buffalo","Water rounds","Check every pump on the wetland boundary.","Wetlands",945,320,[
		["ride","Call Jeep and enter here",945,45,"jeep"],["race","Visit the pumps",1072,105,"jeep",6]]],
	["Langur","Over the wall","Clear the rail and race over the wall to the scaffold.","Stunt square",14,200,[
		["gift","over the rail",15,30],["race","Cross the wall and finish",26,60,"foot",11]]],
	["Langur","Roof crew","Run the relay for the rooftop repair team.","Old City",220,260,[
		["race","Run the relay on foot",146,95,"foot",6],["talk","Check in with the crew",134,30]]],
	["Langur","Up before dawn","Carry a runner's flag up the winding fort road.","Hill fort",154,300,[
		["collect","Pick up the flag",168,30],["deliver","Climb to the gate",223,90,"parcel"]]],
	["Rhino","Hook and line","Check the crane crew's gear at the quay.","Port Bandar",9,220,[
		["gift","through the packing case",12,30],["talk","Meet the crane crew",18,25],["collect","Pick up the slings",48,55,"",3],["deliver","Reach the crane bay",71,40,"parcel"]]],
	["Rhino","Heavy load","Move a shipment of tools between warehouses.","Industrial area",90,240,[
		["ride","Call Jeep and enter here",90,45,"jeep"],["deliver","Drive to the tool shed",8,60,"jeep"],["talk","Exit and sign the docket",17,25]]],
	["Rhino","Night shift","Learn the dock safety patrol from the supervisor.","Port Bandar",76,260,[
		["follow","Walk with the supervisor",50,105],["race","Inspect the quay on foot",14,60,"foot",3]]],
	["Peahen","Grand opening","Find the shop keys and welcome the first customer.","City shops",15,210,[
		["gift","over the delivery box",18,30],["collect","Recover the keys",47,55,"",3],["deliver","Reach the shop",72,40,"parcel"],["talk","Greet the first customer",85,30]]],
	["Peahen","Stock run","Bring team scarves to the stadium shop.","Stadium",70,220,[
		["ride","Call Auto and enter here",70,45,"auto_rickshaw"],["deliver","Deliver the scarves",9,55,"auto_rickshaw"],["talk","Exit and count the stock",20,30]]],
	["Peahen","After hours","Lead the shopkeepers' self-defence club.","Suryanagar",18,300,[
		["race","Run the warm-up",56,55,"foot",3],["fight","Win two practice bouts",70,110,"",2],["talk","Plan the next class",91,35]]],
	["Macaque","Tea round","Bring cups back to the tea cart.","Market",194,180,[
		["gift","over the tea box",190,30],["collect","Gather the cups",164,60,"",4],["deliver","Return to the cart",139,40,"parcel"]]],
	["Macaque","A better pitch","Find a shaded spot with the beach sellers.","Beach island",52,230,[
		["follow","Follow the vendor",77,100],["talk","Agree on a spot",97,35]]],
	["Macaque","Second innings","Race the snack order to the cricket crowd.","Stadium",13,230,[
		["collect","Pick up the snack boxes",27,35,"",2],["deliver","Run to the far stand",68,60,"parcel"]]],
	["Nilgai","Rain signs","Read the hillside springs with a young farmer.","Hill fort",23,270,[
		["follow","Walk with the farmer",48,110],["go","Check the upper spring",73,45],["talk","Share the rain signs",86,30]]],
	["Nilgai","Old seed trail","Recover three heirloom varieties from the fields.","North fields",30,210,[
		["gift","through the field crate",33,30],["collect","Collect heirloom seeds",64,55,"",3],["deliver","Take seeds to the nursery",95,50,"parcel"]]],
	["Nilgai","The long way home","Guide a supply jeep down from the ridge.","Pahadi Hills",1579,330,[
		["ride","Call Jeep and enter here",1579,45,"jeep"],["race","Follow the ridge posts",1436,120,"jeep",7]]],
	["Eagle","Signal ridge","Track down the missing radio beacons before dusk.","Hill fort",42,260,[
		["gift","over the stone parapet",45,30],["collect","Collect the beacons",73,65,"",3],["deliver","Take them to the lookout",91,45,"parcel"]]],
	["Parrot","Market voices","Recover the interviews scattered by a gust of wind.","Market",151,210,[
		["gift","over the market crates",154,30],["collect","Gather the recordings",182,65,"",3],["deliver","Return to the radio van",200,45,"parcel"]]],
	["Peacock","The opening dance","Recover the musicians’ ankle bells before the curtain rises.","Stadium",18,240,[
		["gift","over the stage trunks",21,30],["collect","Collect the bells",49,65,"",3],["deliver","Bring them to the stage",67,45,"parcel"]]],
	["*","Neighbourhood relay","Carry the team colours across the old neighbourhood.","Main road",241,190,[
		["race","Run the relay on foot",183,85,"foot",5],["talk","Meet the timekeeper",172,30]]],
	["*","Departures","Help a traveller find the right airport desk.","Airport",6,160,[
		["talk","Meet the traveller",14,25],["collect","Find the luggage tags",29,35,"",2],["deliver","Reach the desk",40,25,"parcel"]]],
	["*","Lake circuit","Ride the lakeside road before sundown.","Lake",230,310,[
		["ride","Call Bike and enter here",230,45,"motorcycle"],["race","Ride the lake route",376,95,"motorcycle",7]]],
	["*","Keeper's parcel","Take fresh supplies to the lighthouse keeper.","Lighthouse",190,280,[
		["ride","Call Car and enter here",190,45,"hatchback"],["deliver","Drive to the lighthouse",290,75,"hatchback"]]],
]


static func build(data: Dictionary) -> Array:
	var roads := {}
	for road: Dictionary in data.roads:
		roads[road.name] = road
	var jobs := []
	for row: Array in JOBS:
		var road: Dictionary = roads.get(ROADS[row[3]], {})
		var start: int = row[4]
		var job := {"hero": row[0], "role": ROLES[row[0]], "title": row[1], "story": row[2],
			"place": row[3], "id": row[1].to_snake_case(), "points": row[5], "steps": [],
			"start": _at(road, start)}
		for action: Array in row[6]:
			var kind: String = action[0]
			var finish: int = action[2]
			var need: String = action[4] if action.size() > 4 else ""
			var count: int = action[5] if action.size() > 5 else 1
			var text: String = action[1]
			if kind == "gift":
				need = Abilities.of(row[0]).move
				text = need + " " + text
			var points: Array[Vector3] = []
			if kind == "follow":
				count = absi(finish - start)
			for i in range(1, count + 1):
				points.append(_at(road, roundi(lerpf(start, finish, float(i) / count))))
			var radius := 8.0 if need in ["auto_rickshaw", "hatchback", "motorcycle", "jeep"] else 2.5
			job.steps.append({"kind": kind, "text": text, "limit": action[3], "need": need,
				"radius": Park.RADIUS if road.is_empty() else radius, "points": points})
			start = finish
		jobs.append(job)
	var laps := []
	for i in Park.PARKOUR_LAPS:
		laps.append_array(Park.PARKOUR.slice(1))
	jobs.append({"hero": "*", "title": "Park sprint", "id": "park_sprint", "place": "Stunt square",
		"story": "Two laps on foot.", "points": 120, "repeat": true,
		"start": Park.PARKOUR[0], "steps": [
			{"kind": "race", "need": "foot", "points": laps, "text": "Run", "limit": 180, "radius": Park.RADIUS}]})
	jobs.append({"hero": "*", "title": "Stunt loop", "id": "stunt_loop", "place": "Stunt square",
		"story": "One lap. Aim for 65 km/h at the ramp for ring and jump bonuses.", "points": 100, "repeat": true,
		"start": Park.STUNT_LOOP[0], "steps": [
			{"kind": "ride", "need": "stunt", "points": [Park.STUNT_LOOP[0]], "text": "Enter Bike, Jeep or Auto", "limit": 60, "radius": 7},
			{"kind": "race", "need": "stunt", "points": Park.STUNT_LOOP.slice(1), "text": "Ride", "limit": 150, "radius": Park.RADIUS}]})
	return jobs


static func _at(road: Dictionary, sample: int) -> Vector3:
	if road.is_empty():
		return Park.PARKOUR[sample]
	var line: Array = road.line
	var i := sample * 5
	var tangent := Vector3(line[i + 5] - line[i - 5], 0, line[i + 7] - line[i - 3]).normalized()
	var offset := minf(5.0, road.wide * 0.5 - 0.65)
	if sample in road.skip:
		offset = 5.25 if road.name == "north_south" else 3.4
	return Vector3(line[i], line[i + 1] + 0.03, line[i + 2]) + tangent.cross(Vector3.UP) * offset
