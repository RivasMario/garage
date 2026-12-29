# Needs from others
Center trim's console and procedures are in and tested. Nothing open with them.

**Garage app thread**
- `data/areas.js`: `conlock: { area: 'cabin', model: 'model/conlock.glb.txt' }`. The job loads `conlock`, `dash` and `door` (window switch).
- All numbers here are before the 9 cm shift in center trim's `interface.json`: views, pivots, anchors, motions' start places and `interface.json` move with it, `out` and `move` values don't.
- Bake again with the console: `export_area.py -- conlock dash`.
- The snippets are now whole files with `export default`, like yours in `data/windows/`.
