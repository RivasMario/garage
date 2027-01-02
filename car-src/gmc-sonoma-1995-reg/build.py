"""Build 3D GLB files for the 1995 GMC Sonoma Regular Cab (2WD, 4.3L VIN Z TBI).

Run from the repo root:
    python3 car-src/gmc-sonoma-1995-reg/build.py
"""
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(HERE, '..', 'gmc-sonoma-1995-ext'))
import inside  # noqa: E402
from sonoma_model import build_truck  # noqa: E402

KEY = 'gmc-sonoma-1995-reg'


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
        made = [('inside', os.path.join(tmp, 'inside.glb'))]
        inside.build(made[0][1], 'reg')
        if sys.argv[1:] != ['inside']:
            made += zip(('base', 'body', 'wiring'), build_truck('reg', tmp))
        for name, path in made:
            subprocess.run([sys.executable, os.path.join(ROOT, 'car-src', 'tools', 'finish.py'), path, path], check=True)   # shade and grain
            optimize_glb(path)
            subprocess.run(['node', os.path.join(ROOT, 'scripts', 'put-model.mjs'), KEY, name, path], check=True)


if __name__ == '__main__':
    main()
