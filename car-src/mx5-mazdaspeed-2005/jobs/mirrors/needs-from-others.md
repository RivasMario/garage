# What the power mirror job needs from other jobs

- **power-windows** (door): `door_shell` with the mirror pad from its interface.json (middle 78.2, 121, 0.58; two screw holes 3.3 cm in front of and behind the middle; 2.4 cm cable hole), and the inner panel behind the speaker for the connector's clip. Until it is there, the mirror stands alone.
- **power-windows** procedures: `removeDoorTrim`, `fitDoorTrim`, `removeDoorSpeaker`, `fitDoorSpeaker`. The job refers to them by these names and does not run without them.
- **power-windows** file key: `jobs.js` lists `files: ['mirrors', 'door']`. Change `door` if the door's key is different, or leave it out until the door is merged.
- **center-trim**: `dash_shell` with the switch opening (middle 18.5, 75.4, -13.05, facing 0, 0.94, 0.34, 4.4 x 4.4 cm), at most 0.35 cm thick there. Add its file key to `files` as well.
- **center-trim** procedures `removeLowerPanel` and `fitLowerPanel` (parts `dash_lower_panel` and `dash_lower_panel_screw`, manual page 3119). center-trim delivers both. `procedures-fallback.js` holds plain versions, only for tests until then.
- Shared procedures already in the app: `disconnectBattery`, `connectBattery`.
- After the door and the dashboard are merged, take the step pictures again. The views were set without them. `BASE`, `SCREWR`, `SCREWF`, `AWAY` (mirror base) and `SWITCHSIDE`, `SWITCHBACK`, `PLUG` (behind the dash and the speaker) are the ones that may be covered.
