# 2013 Chevrolet Silverado 1500 LT Crew Cab

Rear-wheel drive, short box, US market. So far the outer body, the wheels, the outline of the 5.3L engine and its bay, what is under the truck, and one job: the engine oil and filter.

## Build the 3D files

    pip install bpy
    python3 car-src/chevrolet-silverado-1500-2013/build.py /tmp/silverado
    python3 car-src/chevrolet-silverado-1500-2013/under.py /tmp/silverado/base.glb /tmp/silverado/open.glb
    python3 car-src/tools/finish.py /tmp/silverado/open.glb /tmp/silverado/done.glb
    node scripts/put-model.mjs chevrolet-silverado-1500-2013 base /tmp/silverado/done.glb
    python3 car-src/chevrolet-silverado-1500-2013/under.py
    python3 car-src/chevrolet-silverado-1500-2013/face.py

The second line takes the flat underside off the body and the bed, the third adds shade and grain, and the last two build the parts under the truck and its face (grille, lights, bumpers), without Blender.

With a scan lined up by `car-src/tools/scan.py fit` as the last argument of `build.py`, it also draws the scan from the same places, to compare.

## Where the sizes come from

| Size | Value | Source |
|---|---|---|
| Length, width without mirrors, height, wheelbase | 584.2, 203.2, 187.5, 364.5 cm | velocityjournal.com, 2013 Silverado 1500 Crew Cab LTZ, rear-wheel drive. The LT has the same body |
| Track, front and rear | 68.1 and 67.0 in | The same page. The scan agrees to within 1 cm |
| Tires | 275/55R20 | Read off the scanned truck by its owner. They may not be the size it was sold with: go by the label in the driver's door frame |
| Places of the engine, its oil fill cap and dipstick, and what else is seen in the engine bay | | A second photo scan of the owner's truck, laid over the first one. They agree to within about 2 cm |
| Sides of the engine that the filter and the drain plug are on | | The factory manual, engine oil and filter replacement |
| Order of the pulleys, path of the belt, and what each hose and cable joins | | The factory manual: drive belt, generator, water pump, radiator hoses, surge tank and battery positive cable |
| Front coil springs around the shocks, rack steering, leaf springs at the back | | Wikipedia, Chevrolet Silverado (second generation), and cargurus.com |
| Front brake rotor, rear drum inside | 12.99, 11.61 in | Listings of replacement parts (jegs.com and others). Some trucks have rear discs: look before you buy |
| Shape of the body, lights, bumpers and wheels | | A photo scan of the owner's truck, scaled by the wheelbase |

## Estimates

- The hood, roof and glass are smoothed: shiny paint and glass left dents and holes in the scan.
- The inside of the bed: its floor, its walls and the wheel housings. The scan didn't show them clearly.
- Everything in `under.py` but the sizes above: the frame, arms, axle, transmission, exhaust, tank and spare wheel are typical shapes, scaled from the Sonoma's and placed around the scanned parts. Don't take a measurement or a bolt count from them.
- The front wheels are closed on the inside in this model, so the brakes sit a little further in than on the truck.
- The hood's edges, its hinge line and how far it opens.
- Everything the scan doesn't show from above: the engine below its valve covers, the crankshaft pulley, the belt tensioner, the A/C compressor, the lower hoses, the oil pan, and the exact places and sizes of the filter and the drain plug. The skid plate that some trucks have is not modeled.
- The thickness and exact bends of hoses, belts and cables. Of the wiring only the main branches and the battery positive cable are modeled, and no single wires or plugs.
- The inside of the lamps, the grille's mesh, the fog lamps and the sign in the grille are the usual look of this truck, not taken from the scan. Other badges and lettering are left out.
- Nothing was measured by hand on the truck.
