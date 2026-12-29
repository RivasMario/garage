# Headlights
`build_factory.py` makes the factory `headlamps` for model-src/parts/remodel.blend, `build.py` is the older lamp whose housing the aftermarket one uses.

## Aftermarket
`build_aftermarket.py` makes `../panels/aftermarket_headlamps.blend` (car coordinates): housing, lens, tabs and sockets of the factory `headlamps` from `build.py`, with its own insert. `kit.py`, `nose.py` and `nose.json` belong to it.
Set `LAMPS` to a working folder that holds `groups/headlamps/anchors.json`; the result lands in `groups/aftermarket_headlamps/`.
The rear lamps are `../panels/x_tlamp_am.py`.
