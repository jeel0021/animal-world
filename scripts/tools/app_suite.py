#!/usr/bin/env python3
"""Run selected touch parts with a fresh APK install before every part.
Usage: python3 scripts/tools/app_suite.py <bound agent-device path> <part> [part ...]
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if len(sys.argv) < 3:
    sys.exit(__doc__)
device, parts = sys.argv[1], sys.argv[2:]
folder = ROOT / 'tmp' / 'app_suite'
folder.mkdir(exist_ok=True)
results = []
for part in parts:
    print('CLEAN INSTALL', part, flush=True)
    install = subprocess.run(['sh', 'scripts/tools/emulator.sh'], cwd=ROOT)
    if install.returncode:
        results.append((part, 'INSTALL FAILED'))
        break
    log = folder / f'{part}.log'
    with log.open('w') as output:
        result = subprocess.run([sys.executable, 'scripts/tools/app_test.py', device, part],
                                cwd=ROOT, stdout=output, stderr=subprocess.STDOUT)
    lines = log.read_text().splitlines()
    passed = result.returncode == 0 and lines[-1:] == ['ALL PASS']
    results.append((part, 'PASS' if passed else f'FAIL exit {result.returncode}'))
    print(part, results[-1][1], flush=True)
    if not passed:
        print('\n'.join(lines[-18:]), flush=True)
        break
(folder / 'summary.txt').write_text('\n'.join(f'{part}: {result}' for part, result in results) + '\n')
sys.exit(any(result != 'PASS' for _, result in results))
