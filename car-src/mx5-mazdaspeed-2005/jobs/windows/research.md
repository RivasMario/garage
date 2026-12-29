# NB Miata (1999-2005) slow / jittery power windows: web research
Researched 2026-12-26. "Summary" caveat: pages were read through a summarising fetch tool, so wording is paraphrased. forum.miata.net (the largest owner forum) refuses automated reading (robots), so its threads were NOT read; ranking rests on the sources below.
Support labels: [several owners] [one source] [vendor] [general auto rule] [inference = mine].

## 0. Points that change the plan
- **Rear lower glass guide bushing (roller on the glass, one per window) is a leading NB cause and was not on the brief's list.** See 1.2.
- **NC11-5x-590G appears to be the regulator WITHOUT motor.** Atkins Rotary titles it "w/o Motor" (search-result title only; page did not load). Every catalog lists the motor separately (NC11-58/59-58XA). A Reddit owner says fitting the factory regulator meant opening the motor and spooling the cable, about 4 h. Other sellers do not say.
- **Do not fit a 1999-2000 switch (NC11-66-350B) to a 2001-2005 car or the reverse.** An owner's 1999 with an NB2 switch got constant power to the passenger motor: motor burned out, wiring melted, fuse blew. Another says '99-00 harness attaches on the opposite side and needs pins reversed. [2 owners]
  https://classicmotorsports.com/forum/grm/99-nb-miata-raise-power-window-manually/160171/page1 ; https://grassrootsmotorsports.com/forum/grm/miater-acting-up/84814/page1

## 1. Causes, ranked by how often confirmed in what I could read
Ranking is a judgement from a small set of pages, not a count of failures.

1. **Dry/dirty/hardened grease in metal tracks and dry rubber runs** [several owners, NA and NB]. Cleaning + lube fixed or clearly improved it on many pages; one owner went from about 15 s travel to fast.
   Sign: slow both ways, gradual onset, one side often worse, briefly better after lube or when glass is helped by hand; gritty feel. With the glass unbolted, regulator still stiff = its own rail/carrier; regulator free = glass runs/bushing.
   https://miata.net/garage/lubricating_windows.html ; https://miata.net/garage/miata_window_tlc.html ; https://forum.mx5oc.co.uk/t/slow-window/80639 ; https://forum.mx5oc.co.uk/t/electric-window-help-needed/19648 ; https://libreddit.0x0c.link/r/Miata/comments/azr82z/weekly_miata_diy_thread_march_11_2019/eidlbmw/?context=3 ; https://pol1.lr.ggtyler.dev/r/Miata/comments/adfyul/weekly_miata_diy_thread_january_07_2019/ef6f588/?context=3
2. **Worn, swollen/sticky or missing rear glass guide bushing** [several owners + several vendors]. Sign: glass tilts or goes off centre, binds at its front edge, JERKY; split green plastic or a bushing lying in the door bottom. Vendor says early ones crumble, later NB ones go sticky. NB roller is green.
   https://ilmotorsport.de/en/mx-5-window-bushing-7143 ; https://mx5mania.com.au/collections/trim-1/products/window-roller-wheel-replacement-guide-bush-genuine-mazda-na-nb ; https://www.importitall.co.za/Just-Miata-JMWGB01--Window-Guide-Bushing-Set-of-2-ap-B00ZGAOW4E.html ; Reddit thread above ; NA owner blaming a warped rear white guide: https://miata.net/garage/power_window_fix.html
3. **Guide rail/regulator misaligned, twisted or tightened out of place** [2-3 owners, mostly NA]. Sign: stiff over one part of the travel only, or worse after someone worked in the door. Fix: loosen, run the window, tighten with it about halfway.
   https://forum.mx5oc.co.uk/t/window-regulator-disassembly/94640 ; power_window_fix and Reddit Jan 2019 above
4. **Switch contacts burned/dirty; voltage loss** [several owners, mostly NA switches]. Sign: hesitates or works only in some switch positions, better with engine running, poor volts at the motor under load. Vendors note dragging glass also cooks the switch, so fix drag too.
   https://www.miata.net/garage/powerwin/index.html (rebuilt contacts, full speed back; cleaning alone lasted about 4 years) ; https://miata.net/garage/CleaningSwitch.html ; mx5oc 19648 (dry solder joints seen)
5. **Low battery/charging** [2 owners, one thread]. Sign: BOTH windows slow engine off, better engine running. (mx5oc 19648.) An unsolved NB case slows only when hot: https://forum.mx5oc.co.uk/t/power-windows-operate-normally-but-slows-as-engine-runs-for-a-few-hours/128013
6. **Frayed/snapped cable; broken plastic cable keeper** [several owners; NA mostly, one 2003 repair]. Sign: loud snap and glass drops, motor runs but glass does not follow, or stops at the same height. STOP using the switch: cable wraps on itself, blows the fuse, damages the drum.
   https://miata.net/garage/window.html ; https://forum.mx5oc.co.uk/t/replacing-mk1-electric-window-cable/101520 ; broken keeper catching the guide: https://sites.google.com/site/yourmiata/miata-diy-projects/power-window-fix
7. **Worn motor / dried grease in the cable drum** [drum grease: 2 owners; worn brushes: no Miata page confirmed]. Sign: good volts at the connector, glass and rail free, still slow; hot motor. https://forum.mx5oc.co.uk/t/sticking-electric-windows-cure/27226
8. **Hardened belt molding / misset stops** [one owner for a perished seal; stops not confirmed as a slowness cause]. Sign: squeak, streaks, drag along the whole beltline; stops act only at the very top. (mx5oc 27226)
9. **Chafed door-boot wires: NOT confirmed for NB** in anything read. Generic check only: behaviour changes when the door moves or the boot is wiggled.

## 2. Lubricants
- Metal rail, carrier, pulleys, cable: white lithium grease [several owners]. Counter-reports: one owner's lithium gummed and made it harder, silicone worked better (Reddit Mar 2019); others use silicone/Shin-Etsu grease in the regulator. **Clean old grease out first** (several).
- Rubber/felt runs: silicone spray labelled for rubber, or Shin-Etsu type silicone grease [several owners].
- Avoid: petroleum greases on the plastic rollers (miata_window_tlc); graphite grease made one car slower (power_window_fix); lithium grease on rubber, since its petroleum oil can swell it (https://oil-store.co.uk/blog/is-white-lithium-grease-safe-for-rubber/ vendor); soaking rubber in WD-40, about 50% mineral spirits (https://www.slashgear.com/1902469/wd-40-rubber-is-it-safe-use/?zsource=aol). WD-40 is used as a solvent on metal rail, then wiped off.
- Keep silicone away from switch/electrical contacts (lubricating_windows). Shield glass with cardboard.

## 3. Electrical numbers: ALL general, none Miata-specific
- Voltage drop limits: wire 0.20 V, switch 0.30 V, ground 0.10 V, connection 0 V, measured with the motor running. Fluke: https://www.fluke.com/en-th/learn/blog/automotive/electrical-automotive-troubleshooting [general auto rule]
- Motor connector under load: within about 1.5 V of battery; over 1.5-2 V lost = circuit problem; under 10.5 V engine running = check switch/connectors. Draw 5-10 A normal, over 15 A = tired motor or heavy drag. Single unsourced article: https://7zap.com/cs/articles/electrical/one-power-window-is-slow-only-when-hot-motor-wear-dry-tracks-or-voltage-loss-under-load
- Start-up spike about 19-20 A is a BMW bulletin figure: https://www.underhoodservice.com/power-window-regulator-replacement/ . A Chrysler forum guesses 2-3 A per motor, so amp figures disagree. Best practice: compare left with right on the same car [inference].
- Polarity reverses with direction (+12/-12 V), and an unloaded meter reading can look fine on a bad contact: test with the motor connected [inference from Fluke].
- The factory fuse is 30 A; no published NB motor current found.

## 4. Fasteners
| Item | Size | Support |
|---|---|---|
| Glass to regulator, 3 bolts | 10 mm (Phillips head also) | Moss NB sheet; NB PDF ("M10 deep socket"); miataturbo; door_glass says Phillips, hand tight. Agree |
| Upper stops | 10 mm | Moss, miataturbo, door_glass. Agree |
| Bushing/guide on glass | T30 Torx | Moss, NB PDF. DISAGREES: power_window_fix (older Eunos) lists T40 |
| Motor, 3 bolts | 10 mm | Moss NA sheet only |
| Guide rail, 2 upper + 2 underneath | 14 mm | Moss NA sheet; miataturbo (NA). Not confirmed on an NB page |
| Trim: 3 screws | Phillips | agree |
| Trim: clips | 3 push clips + 6 push-in clips (NB) | Moss |
Stop count: NB PDF says passenger 2, driver 1; Moss says 2 per door. Unresolved: count on the car.
Sources: https://mossmiata.com/media/instructions/909-925_INST.pdf (done on a 1996 and a 1999) ; https://mossmiata.com/media/instructions/907-116_907-117_INST.pdf (1990-97) ; https://www.miata.net/garage/window_guide_replacement_NB.pdf ; https://www.miataturbo.net/general-miata-chat-9/manual-power-window-conversion-57321/ ; https://miata.net/garage/door_glass.html

## 5. Part numbers (R = passenger, L = driver on US cars)
"Guide" = 1999-2004 collision parts guide: https://www.miata.net/garage/90-99Parts/NB_collision_guidepdf.pdf ; MPN = mazdapartsnow.com.
| Part | R | L | Status |
|---|---|---|---|
| Power regulator | NC11-58-590G | NC11-59-590G | Confirmed 2+. Current; they REPLACE -E/-F (R) and -590..-F (L). No later number found |
| Motor | NC11-58-58XA | NC11-59-58XA | Confirmed 2+. L replaces NC11-59-58X, -560D, -560H |
| Motor, aftermarket | Dorman 742-800 | Moss 907-260 | single source each |
| Switch 2001-05 black | NC72-66-350-02 | (one unit) | Confirmed 2 (MPN, SPS). Not shown superseded |
| Switch other colours | -21 (2001-03), -80 (2003-05) | | single source (MPN) |
| Switch 1999-2000 | NC11-66-350B-02 / -21 | | MPN; -21 also Moss. NOT for a 2005 |
| Rear glass guide | NA01-58-603D | NA01-59-603D | Confirmed 2+ |
| Front division channel (late) | NC10-58-604A | NC10-59-604A | Confirmed 2 (Guide, MPN) |
| Outer belt molding | NA01-58-810F | NA01-59-810F | Confirmed 2+; replaces -810E |
| Inner belt, front 2001-05 | NC11-58-821 | same | Confirmed 2+ |
| Inner belt, rear | NA01-58-821A | same | Confirmed 2 |
| Glass stopper / washer / grommet / stop | H001-58-546 / NA01-58-523 / B235-58-502 / J002-58-910A | same | first three confirmed 2; J002 single (MPN) |
| Door screen 2001-04, Bose | N067-58-861D | N067-59-861E | single (Guide; ends 2004, 2005 unverified) |
| Door screen 2001-04, no Bose | N066-58-861D | N066-59-861E | same |
| Trim clips | front GA2A-68-AB1A (2/side), rear G350-68-AB1 (4/side), upper B467-68-AC3-02 (2/side) | | single (Guide, 1999-2003) |
| Trim clip per Moss | G352-68-ABX (905-218, 1990-2005) | | single; differs from Guide |
| Guide bushing, both doors | Moss 909-925 Delrin pair; IL Motorsport NAB-7058195 is a shop code | | Mazda OEM number NOT found |
Not found: separate upper/lower cable guides or a butyl part number. No NB cable kit found; UK kits are NA. Moss sells an NA drum.
Do not order Dorman 748-474 / 749-475: those are 2006-15.
Links: https://www.mazdapartsnow.com/oem-mazda-miata-window_regulator ; https://www.mazdapartsnow.com/oem-mazda-miata-window_motor ; https://www.mazdapartsnow.com/oem-mazda-miata-window_switch ; https://www.mazdapartsnow.com/oem-2005-mazda-miata-window_channel ; https://www.mazdapartsnow.com/oem-mazda-miata-weather_strip ; https://www.tascaparts.com/oem-parts/mazda-window-regulator-nc1158590g ; https://www.mazdaswag.com/oem-parts/mazda-window-regulator-nc1158590g ; https://www.mazdapartsconnect.com/oem-parts/mazda-genuine-oem-power-window-regulator-ndash-driver-rsquo-s-side-lh-part-nc11-59-590g-nc1159590g ; https://sps-motorsportshop.com/en/Window-regulator-MX-5-NB-NBFL-left/NC11-59-590G ; https://www.atkinsrotary.com/99-05-Miata-Right-Power-Window-Regulator-w-o-Motor-NC11-58-590G.html (not loaded) ; https://www.coxmazdaparts.com/oem-parts/mazda-motor-nc115958xa ; https://mossmiata.com/1999-2005-mx-5-miata/907-138-power-window-motor-by-mazda-driver ; https://mossmiata.com/907-260-power-window-motors-driver-s-side ; https://www.finditparts.com/products/7021364/dorman-742-800 ; https://sps-motorsportshop.com/shop/en/part-shop/oem-parts/mazda-mx-5-nbfl-2001-2005/interior/3363/window-switch-mx-5-nbfl-black ; https://mossmiata.com/1999-2005-mx-5-miata/902-891-window-switch-by-mazda-tan ; https://www.coxmazdaparts.com/oem-parts/mazda-guide-channel-na0158603d ; https://www.originalmazdaparts.com/oem-parts/mazda-belt-weather-strip-nc1158821 ; https://www.miata.net/garage/beltline/index.html ; https://mossmiata.com/905-218-door-panel-clip-by-mazda ; https://mossmiata.com/window-bush-improved-replcmt-delrin-2

## 6. Working method and hazards
- No-disassembly first try: window UP, stand between door and body, spray through the straw into the metal track at the latch end; silicone on the rubber run; cycle (Reddit Mar 2019). Or window down, spray up the rubber run, cycle 2-3 times (mx5oc 80639).
- Panel off, rail cleaned in place: solvent cloth in hooked needle-nose pliers for the rail corners, pipe cleaner for the roller axle, then fresh grease (Reddit Jan 2019).
- Glass bolts: window low, two bolts show in the LARGE lower hole; raise until the third shows in the SMALL hole above and to the right (Moss). Note the full-up height and mark stops first. Hold each stop from inside so it does not fall.
- Holding the glass: owner of a stuck NB rejected tape and wedged pool-noodle sections zip-tied under the glass; dowel or clamps also suggested. No Miata page read recommends tape.
- Never run the motor with its cables off the rail; it unspools (miataturbo). Do not twist or trap cable; mark clip holes.
- Glass can crack if guide bolts are overtightened (power_window_fix). Black butyl softens in heat and sticks to everything.
- Sharp panel edges and fingers in the regulator: common sense; no Miata page read states them. Unplug the motor or pull the fuse before reaching in [inference]. Drum/cable springs hold tension: remove only with slack (cable reviews https://www.reviews.co.uk/product-reviews/store/mx-parts/14578).
- Glass alone vs regulator test: unbolt glass, run the regulator empty (mx5oc 94640).

## 7. Dimensions
None found for glass travel, regulator length, motor diameter or door length. Only weights: motor 1.90 lb, rear guide 1.30 lb (MPN). Measure on the car.

## Not verified
Miata.net forum threads; Flyin' Miata video (posted 2026-03-20, names worn guides and tired regulators, https://flyinmiata.com/blogs/news/slow-windows-aint-nobody-got-time-for-that); NB socket size for the 14 mm rail nuts; any Miata motor current; brush wear; door-boot chafing; OEM bushing number; 2005 screen number.
