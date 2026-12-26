"""Checks the costume list before an app build: python3 scripts/hero/check_skins.py
A wrong colour, date, name or pattern stops the build here and not on a player's phone."""
import datetime, hashlib, json, re, sys
from pathlib import Path
root = Path(__file__).resolve().parents[2]/'assets/skins'; bad = []
KEYS = {'id', 'title', 'main', 'second', 'trim', 'fur', 'print', 'print_colour', 'print_size', 'print_on', 'shine', 'glow', 'from', 'until', 'shared'}
book = json.loads((root/'skins.json').read_text()); masks = json.loads((root/'masks.json').read_text())
if '*' not in book: bad.append('the list "*" is missing, leave it empty instead: "*": []')
for model in masks:
    if not (root/f'{model}_MASK.webp').exists(): bad.append(f'{model}: no mask picture')
for model, skins in book.items():
    if model != '*' and model not in masks: bad.append(f'{model}: has no mask yet, run skin_masks.py')
    seen = [] if model == '*' else [s.get('id') for s in book.get('*', [])]; titles = [] if model == '*' else [s.get('title') for s in book.get('*', [])]
    for s in skins:
        name = f"{model} {s.get('id')}"
        def no(why): bad.append(f'{name}: {why}')
        for key in s.keys()-KEYS: no(f'unknown word "{key}"')
        if not re.fullmatch(r'[a-z0-9_]+', str(s.get('id', ''))): no('id needs small letters, digits or _')
        if s.get('id') in seen: no('this id is used twice')
        if not s.get('title') or s['title'] in titles: no('title is missing or used twice')
        seen.append(s.get('id')); titles.append(s.get('title'))
        if not s.keys() & {'main', 'second', 'trim', 'fur', 'print', 'shared'}: no('changes nothing')
        for key in s.keys() & {'main', 'second', 'trim', 'fur', 'print_colour'}:
            if not re.fullmatch(r'#[0-9A-Fa-f]{6}', str(s[key])): no(f'{key} is no colour like #A3182A')
        if s.get('shared') and not all((root.parent/f'shared/{q}.webp').exists() for q in (model, model+'_MASK', 'Grain')): no('has no small sheet yet, run shared_sheet.py')
        if 'print' in s:
            on = {'main': ['main'], 'second': ['second'], 'both': ['main', 'second']}.get(s.get('print_on', 'main'))
            if not (root/f"patterns/{s['print']}.webp").exists(): no(f"no pattern called {s['print']}")
            if 'print_colour' not in s: no('print needs print_colour')
            if on is None: no('print_on is main, second or both')
            elif not s.keys() >= set(on): no('a printed cloth needs its own colour too')
        for key in s.keys() & {'shine', 'glow', 'print_size'}:
            if not isinstance(s[key], (int, float)) or s[key] < 0 or (key == 'shine' and s[key] > 1): no(f'{key} is out of range')
        if ('from' in s) != ('until' in s): no('an event needs from and until')
        elif 'from' in s:
            try:
                if datetime.date.fromisoformat(s['from']) > datetime.date.fromisoformat(s['until']): no('ends before it starts')
            except ValueError: no('dates look like 2027-03-18')
for name, was in json.loads((Path(__file__).parent/'people_colours.json').read_text()).items():
    if hashlib.sha256((root.parent/'people'/name).read_bytes()).hexdigest() != was: bad.append(f'{name} changed: its extra colours are old, run people_colours.py')
print('\n'.join(bad) if bad else f'SKINS OK: {sum(map(len, book.values()))} costumes, {len(masks)} masks'); sys.exit(bool(bad))
