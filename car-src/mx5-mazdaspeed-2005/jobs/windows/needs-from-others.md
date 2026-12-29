# Needs from others
- **Central locking**: `locks` file and parts. The job uses `lock_switch`, which goes on and off with the trim.
- **App (rebuild thread)**: `lock_switch` exists on the driver's door only. With the passenger's side chosen it stays on screen, floating behind the glass. Hide it there, for example with a `side: 'driver'` mark on the part.
- **Center trim**: console with the opening for the window switch (`dash_console`). Until it is merged the switch stands alone. Then add its file key to `files` in jobs.js.
- **Mirrors, central locking**: `related` names `mirrors` and `centralLocking`. Take a line out if that job isn't merged yet.
- **Shared**: `disconnectBattery` and `connectBattery`, already in the app. `doorEdges`, `ignitionOff` and `spray` in safety.js are shared with central locking.
