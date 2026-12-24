"""Makes all sounds, or some: sh scripts/sound/make.sh [effects vehicles places jungle city ...]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import effects
import music
import places
import vehicles

for word in sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ():
    if word in music.PIECES:
        music.main([word])
    else:
        {"effects": effects, "vehicles": vehicles, "places": places}[word].main()
