"""Build 3D GLB files for the 1995 GMC Sonoma Extended Cab (2WD, 4.3L VIN Z TBI).

Run from the repo root:
    python3 car-src/gmc-sonoma-1995-ext/build.py            # everything
    python3 car-src/gmc-sonoma-1995-ext/build.py inside     # only what turns inside the engine, gearbox and axle
    python3 car-src/gmc-sonoma-1995-ext/build.py ac         # only the complete A/C, a few seconds
    python3 car-src/gmc-sonoma-1995-ext/build.py sway       # only the rear sway bar mockup
    python3 car-src/gmc-sonoma-1995-ext/build.py lmc        # only the LMC Truck try-on parts
"""
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
import ac  # noqa: E402
import inside  # noqa: E402
import lmc  # noqa: E402
import sway  # noqa: E402
from sonoma_model import build_truck  # noqa: E402

KEY = 'gmc-sonoma-1995-ext'


def optimize_glb(path):
    npx = shutil.which('npx')
    if not npx:
        return
    opt = path + '.opt.glb'
    res = subprocess.run([
        npx, '-y', '@gltf-transform/cli', 'optimize', path, opt,
        '--compress', 'meshopt', '--texture-compress', 'webp',
        '--join', 'false', '--flatten', 'false', '--palette', 'false',
    ])
    if res.returncode == 0 and os.path.exists(opt):
        os.replace(opt, path)


def main():
    with tempfile.TemporaryDirectory() as tmp:
        extra, asked, made = {'inside': inside, 'ac': ac, 'sway': sway, 'lmc': lmc}, sys.argv[1:], []
        for name in [n for n in extra if n in asked or not asked]:
            made.append((name, os.path.join(tmp, name + '.glb')))
            extra[name].build(made[-1][1])
        if not asked:
            made = list(zip(('base', 'body', 'wiring'), build_truck('ext', tmp))) + made
        for name, path in made:
            subprocess.run([sys.executable, os.path.join(ROOT, 'car-src', 'tools', 'finish.py'), path, path], check=True)   # shade and grain
            optimize_glb(path)
            subprocess.run(['node', os.path.join(ROOT, 'scripts', 'put-model.mjs'), KEY, name, path], check=True)


if __name__ == '__main__':
    main()
