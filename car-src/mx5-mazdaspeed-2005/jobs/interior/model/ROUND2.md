# Round 2: everything moves onto the real metal (read after BRIEF.md)
`anchors.json` and `place.json` are new. Your round-1 script `m_NAME.py` is good work: keep it, change what the new places need, fix the faults named in your task. Copy it to `r1/` first. Joint corrections now go to `out/NAME.r2.json` (same format; only entries you change or add). Round-1 corrections are already merged.
Metal, all sheets given by their cabin face (cm; |x| = both sides). The metal is being built by someone else, source `/mnt/project-files/garage-app/incoming/rear-body/rear_if.py` (its y values behind 168.5 are before a move of up to 1.9 to the rear; the numbers here are final).
- Floor z -54.75, y 80..168.5 (place.json floor_z). In front of y 80: `body` / toe board as in ref/body.blend, ref/pedals.blend; blend to it. Then ramp to about (y 184, z -36.6), (190, -33.3), flat shelf z -33.3 to the riser at y 200.5. Riser goes up to z -14.35, there the package shelf runs to the rear.
- Two cross beams under the seat, top z -46.75, y 115..123 and 159..167, |x| 26..62.3. Seat feet stand on them at x 28.5 and 57.
- Tunnel section (x, top z): (0,-38.1) (7.5,-38.2) (9.6,-38.5) (11.6,-39.3) (13,-41.2) (14.2,-42.6) (24.4,-42.6) (25.2,-43.4) (25.2, floor). The flat shoulder x 14.2..24.4 carries the parking brake lever. On the ramp the tunnel keeps its height and sinks into the ramp.
- Sill top z -47.5, |x| 62.6..75.9; inner wall x 62.6 down to the floor. Side wall behind the door: inner face |x| 66.05, y 191.9..215.9, from the sill top up. Jamb y 189..191, |x| 66.3..79.5, up to z 3.8. Belt line ledge |x| 57..69, y 188..203, top z 4.1.
- Belt tower: box |x| 55.7..66, y 202.9..215.9, top plate z 6, floor z -26, inner wall at |x| 55.7 (y 204.9..215.9), open to the front below z -1. Slot for the belt in top plate and front edge: x 57.5..63.5, y 202.9..206.1.
- Windbreaker trim (`speaker_deck`, model-src/jobs/speakers) ends up at (0,-1.9,+0.7) from where it is in the file; front about y 203. It will be narrowed to |x| < 54.6 where it now cuts the quarter trim.
Space limits between groups (keep your side):
- Seat: nothing below z -40.4 where |x| < 25.4; seat inner side stays at x >= 13.4; back stays in front of y 201 below z 13; outboard side as in round 1.
- Carpet: at most 1.0 above metal on the tunnel (top of the shoulder -41.6), 1.2 on the floor, .8 on the beams and on the sill top; edge on the sill at x 64.2. On the tunnel its opening for the lever is the one written by parking brake (`trim.hbrake_opening`: x 13.6..20.4, y 150..168.5, corner radius 1.5).
- Scuff plate: underside over the carpet edge (x < 64.4) at or above z -46.6.
- Lever, bracket and boot: |x| 9.4..20.2, below z -40.6 for x > 13.6. Center console wall stands at x 9.0 there.
- Quarter trim skin: inner face over the tower at x 55.0..55.3, front y 200.9..201.6 over the tower, top z 6.5..6.9; retractor stays inside x 56..65.9, y 203.2..215.6.
Time: scripts finish in about a minute, 24 samples or fewer. Look at close-ups of your own parts only, plus the neighbour you touch (`--files` takes several names; neighbours' files may still be the old ones while others work). Final report at most 150 words.
