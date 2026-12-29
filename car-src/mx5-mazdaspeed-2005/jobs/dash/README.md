# Center panel, airbag switch and lighter
File key `dash`, 44 objects, about 150,000 triangles before packing, 1.84 MB packed. Job `centerPanel` with two versions: `factory` (64 steps) and `measure` (46 steps).

## Procedures
`removeConsole`, `refitConsole`, `removeCenterPanel`, `removeTransceiver`, `inspectAirbagPlug`, `fitHeaterCovers`, `buildCenterPanel`, `fitCenterPanel`, `checkAirbagSwitch`, `measureConsoleGap`, `measureCenterPanel`, `refitCutPanel`; for other jobs `removeRadio`, `fitRadio` (battery and connectors stay connected), `removeLowerPanel`, `fitLowerPanel`.

## Counts from the manual
Console 5 screws (4526). Center panel 2 screws, 4 side clips, 2 top clips (4514). Airbag switch connector 8 places, 6 wires, 2 bulbs (3617, 4686, 4689). Lower panel 1 screw (3119). Heater panel end covers 2 (4964).

Release levers: bracket with 1 bolt on the floor's ramp, fuel door and trunk lever on one pin (4553, 4560). The front of each lever is lifted (owner's quick guide).

## Estimates
Trays: outline, size and spacing from the car, about 0.5 cm; their depth and lid hinges are guesses. Release levers: place, size and which side is which (driver's side fuel, read from the drawings). Their cables are in `jobs/locks/` (`release_cables.py`); the shelf behind the levers is high enough for them to pass under it.
Place of the whole dash and its 22 degree tilt, depths behind the panel, screw and clip places, transceiver bracket, its cable and screws, radio plugs, loom paths, dashboard ends. Proportions of radio, heater panel, transceiver, vents and console front are fitted to the two photos (about 0.5 cm).

## Not confirmed on the car
- Whether the airbag switch connector is still there and unchanged. By the wiring diagram an unplugged switch reads the same as ON, so the job treats the passenger airbag as live.
- Whether the ignition key turns a replacement switch. Phillips size. How the transceiver is fastened and where its main unit is. How the radio is held.
- Part number of the heater panel end covers: not found.

## Tests
- `check-data.mjs`: no fault from this job. All steps of both versions looked at, with cluster, door and conlock loaded.
- `x_dash.py`: 0 overlaps between closed parts. Connection check: open are only the joints to the body (`tunnel.body`, `dash.crossbar_l/_r`), which close or need setting after the 9 cm shift.
- Build: `dash_shell.py`, `dash_panel.py`, `dash_console.py`, then `x_dash.py`, then `export_area.py -- dash - 24`.

## Transceiver
It comes out for good, with main unit, power cable, fuse holder and antenna. Only its front panel and one cable are modeled; the places of the rest are not known.
