"""Make the small sheet and mask of a hero for the shared material: face and jacket keep every pixel, the plain rest is half as high, because the shared grain gives the fine detail back.
python3 scripts/hero/shared_sheet.py Tiger      writes tmp/share/<Name>_SHEET.png, 1024 x 768, and <Name>_MASK.png, 512 x 512.
The six main heroes have one layout, so assets/shared/Shared.gdshader finds the places by itself. Rows 0 to 517 stay, rows 464 to 959 come below them in 250 rows."""
import subprocess, sys
for n in sys.argv[1:]:
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'assets/heroes/textures/{n}.webp', '-filter_complex', '[0]split[a][b];[a]crop=1024:518:0:0[f];[b]crop=1024:496:0:464,scale=1024:250:flags=lanczos[r];[f][r]vstack', f'tmp/share/{n}_SHEET.png'], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'assets/skins/{n}_MASK.webp', '-vf', 'scale=512:512:flags=area', f'tmp/share/{n}_MASK.png'], check=True)
