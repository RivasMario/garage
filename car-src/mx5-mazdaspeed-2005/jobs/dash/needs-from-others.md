# Needs from others
**Garage app thread**
- `data/areas.js`: `dash: { area: 'cabin', model: 'model/dash.glb.txt' }`. The job loads `dash`, `conlock`, `door`, `cluster`; add `vents` if the open vent holes look odd in the pictures.
- `removeLowerPanel` and `fitLowerPanel` here replace the fallback of the mirror job. In the current test copy the fallback is still in and overrides these.
- 9 cm shift: object lists are in `interface.json`, `cabin_shift`.
- Leave `dash_radio_loom` out once the wiring model has its own loom (part, details and joint `harness.radio`, `harness.radio_loom`).
- `spare` and `until` name the version `centerPanel/factory`.

**Console lock**
- Put `removeWindowSwitch` before `removeConsole` and `fitWindowSwitch` after `refitConsole` in checks.js (one console screw is under that switch), and add `dash_shift_boot` to the upside-down pose.
- The view from below on the lock (steps in `tightenLidLock`, `replaceLidLock`) is blocked with the real console. Set it again.

**Power windows**: `door_window_switch` cuts 0.23 cm into the top of `dash_console` at y 107.6 to 110.5.
**Mirrors**: joint `switch.dash` should name `dash_lower` instead of `dash_shell`.
**Gearbox (remodel thread)**: turret is at y 93, the console needs it at y 102 after the shift.
