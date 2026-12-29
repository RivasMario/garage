# Central locking: checks

Ids ending in `_p` are for the passenger’s door, `_d` for the driver’s. Both have the same checks.

```
what: What doesn’t work?
  - A door
      remoteLock: Which lock knobs go in?
        - Both
            unlockOnce: Does the driver’s knob come out?
              - Yes
                  unlockTwice: Does the passenger’s knob come out?
                    - Yes
                        switchBoth: Which doors follow?
                          - Both
                              keyDriver: What happens?
                                - Both doors follow
                                    keyPassenger: What happens?
                                      - Both doors follow
                                          repeat: Does a door miss a command?
                                            - Never
                                                = normal: Locks work normally
                                            - The passenger’s
                                                knob_p: How does the knob move?
                                                  - Freely
                                                      listen_p: What does the lock do?
                                                        - Silent
                                                            hinge_p: When does the lock work?
                                                              - Only in some door positions
                                                                  plugHinge_p: How was the connector?
                                                                    - Loose, wet or corroded
                                                                        = badConnector_p: Passenger’s door connector dirty or loose
                                                                    - Tight and clean
                                                                        = brokenWire_p: Passenger’s door wire broken
                                                              - Never
                                                                  [trimOff_p: run removeDoorTrim]
                                                                  [screenOff_p: run removeDoorScreen]
                                                                  plug_p: How was the plug?
                                                                    - Loose, dirty or corroded
                                                                        = loosePlug_p: Passenger’s lock plug dirty or loose
                                                                    - Tight and clean
                                                                        power_p: When does the test light flash?
                                                                          - On lock and on unlock
                                                                              direct_p: What does the lock do?
                                                                                - Locks and unlocks firmly
                                                                                    = loosePlug_p: Passenger’s lock plug dirty or loose
                                                                                - Silent, weak or one way only
                                                                                    = wornActuator_p: Passenger’s lock actuator worn
                                                                                - None of these
                                                                                    = none: Cause not found
                                                                          - On one of them only
                                                                              plugBody_p: How was the connector?
                                                                                - Loose, wet or corroded
                                                                                    = badConnectorOpen_p: Passenger’s door connector faulty
                                                                                - Tight and clean
                                                                                    moduleOut_p: When does the test light flash?
                                                                                      - On lock and on unlock
                                                                                          = brokenWire_p: Passenger’s door wire broken
                                                                                      - On one of them only
                                                                                          = moduleDeadDoor_p: No output to the passenger’s door
                                                                                      - Never
                                                                                          = moduleDeadDoor_p: No output to the passenger’s door
                                                                          - Never
                                                                              > plugBody_p (see above)
                                                              - In every position
                                                                  = none: Cause not found
                                                        - Buzzes or clicks weakly
                                                            > trimOff_p (see above)
                                                        - Clicks and works now
                                                            > hinge_p (see above)
                                                  - Stiff, or it sticks halfway
                                                      = stiffLatch_p: Passenger’s latch stiff
                                                  - Loose, and the door doesn’t lock
                                                      = looseCable_p: Passenger’s lock cable off
                                            - The driver’s
                                                knob_d: How does the knob move?
                                                  - Freely
                                                      listen_d: What does the lock do?
                                                        - Silent
                                                            hinge_d: When does the lock work?
                                                              - Only in some door positions
                                                                  plugHinge_d: How was the connector?
                                                                    - Loose, wet or corroded
                                                                        = badConnector_d: Driver’s door connector dirty or loose
                                                                    - Tight and clean
                                                                        = brokenWire_d: Driver’s door wire broken
                                                              - Never
                                                                  [trimOff_d: run removeDoorTrim]
                                                                  [screenOff_d: run removeDoorScreen]
                                                                  plug_d: How was the plug?
                                                                    - Loose, dirty or corroded
                                                                        = loosePlug_d: Driver’s lock plug dirty or loose
                                                                    - Tight and clean
                                                                        power_d: When does the test light flash?
                                                                          - On lock and on unlock
                                                                              direct_d: What does the lock do?
                                                                                - Locks and unlocks firmly
                                                                                    = loosePlug_d: Driver’s lock plug dirty or loose
                                                                                - Silent, weak or one way only
                                                                                    = wornActuator_d: Driver’s lock actuator worn
                                                                                - None of these
                                                                                    = none: Cause not found
                                                                          - On one of them only
                                                                              plugBody_d: How was the connector?
                                                                                - Loose, wet or corroded
                                                                                    = badConnectorOpen_d: Driver’s door connector faulty
                                                                                - Tight and clean
                                                                                    moduleOut_d: When does the test light flash?
                                                                                      - On lock and on unlock
                                                                                          = brokenWire_d: Driver’s door wire broken
                                                                                      - On one of them only
                                                                                          = moduleDeadDoor_d: No output to the driver’s door
                                                                                      - Never
                                                                                          = moduleDeadDoor_d: No output to the driver’s door
                                                                          - Never
                                                                              > plugBody_d (see above)
                                                              - In every position
                                                                  = none: Cause not found
                                                        - Buzzes or clicks weakly
                                                            > trimOff_d (see above)
                                                        - Clicks and works now
                                                            > hinge_d (see above)
                                                  - Stiff, or it sticks halfway
                                                      = stiffLatch_d: Driver’s latch stiff
                                                  - Loose, and the door doesn’t lock
                                                      = looseCable_d: Driver’s lock cable off
                                            - Both together
                                                modulePower: Is the test light on?
                                                  - On
                                                      moduleGround: Is the test light on?
                                                        - On at both
                                                            = moduleDead: Lock control module faulty
                                                        - Off at one or both
                                                            = noSupply: No power or ground at the module
                                                  - Off
                                                      = noSupply: No power or ground at the module
                                                  - Flickers when the plug is moved
                                                      = moduleLoose: Lock control module plug loose
                                      - The driver’s door doesn’t follow
                                          [keyPlug_p: run removeDoorTrim]
                                          [keyScreen_p: run removeDoorScreen]
                                          keyOhms_p: What do you measure?
                                            - All three values are right
                                                = switchWire: Switch wiring faulty
                                            - One or more are wrong
                                                = keySwitch_p: Passenger’s key cylinder switch faulty
                                      - The key is hard to turn
                                          = stiffKey_p: Passenger’s key cylinder stiff
                                - The passenger’s door doesn’t follow
                                    [keyPlug_d: run removeDoorTrim]
                                    [keyScreen_d: run removeDoorScreen]
                                    keyOhms_d: What do you measure?
                                      - All three values are right
                                          = switchWire: Switch wiring faulty
                                      - One or more are wrong
                                          = keySwitch_d: Driver’s key cylinder switch faulty
                                - The key is hard to turn
                                    = stiffKey_d: Driver’s key cylinder stiff
                          - Neither
                              [switchTrim: run removeDoorTrim]
                              switchOhms: What do you measure?
                                - The values are right
                                    = switchWire: Switch wiring faulty
                                - One or more are wrong
                                    = badSwitch: Door lock switch faulty
                          - Driver’s only
                              > knob_p (see above)
                          - Passenger’s only
                              > knob_d (see above)
                    - No
                        > knob_p (see above)
              - No
                  > knob_d (see above)
        - Driver’s only
            > knob_p (see above)
        - Passenger’s only
            > knob_d (see above)
        - Neither
            lockSwitch: Which doors follow?
              - Both
                  spareRemote: Do the doors lock?
                    - Yes
                        = remoteBattery: Remote battery weak
                    - No
                        keylessFuse: How are the fuses?
                          - One is blown
                              = blownKeylessFuse: ROOM or METER fuse blown
                          - Both are good
                              = keyless: Remote not recognized
                    - I have only one remote
                        = remoteBattery: Remote battery weak
              - Neither
                  lockFuse: How is the fuse?
                    - Blown
                        = blownFuse: D.LOCK fuse blown
                    - Good
                        > modulePower (see above)
              - Driver’s only
                  > knob_p (see above)
              - Passenger’s only
                  > knob_d (see above)
  - The trunk
      trunkShut: Does the lid stay shut?
        - Yes
            trunkRemote: Does the lid open?
              - Yes
                  trunkLever: Does the lid open?
                    - Yes
                        trunkKey: What happens?
                          - Lid opens
                              = trunkWorks: Trunk lock works
                          - Key is hard to turn
                              = trunkKeyStiff: Trunk key cylinder stiff
                          - Key turns, lid stays shut
                              trunkOther: Does the lid open?
                                - Yes
                                    [trunkTrimRod: run removeTrunkTrim]
                                    trunkRodLook: What do you find?
                                      - Rod loose at one end
                                          = trunkRod: Trunk key rod loose
                                      - Rod moves, lock is stiff
                                          = trunkStiff: Trunk latch dirty or stiff
                                      - None of these
                                          = none: Cause not found
                                - No
                                    = none: Cause not found
                    - No
                        trunkLeverOn: Does the lever open the lid now?
                          - Yes
                              = trunkLeverOff: Trunk lever was switched off
                          - No
                              [trunkTrimCable: run removeTrunkTrim]
                              trunkCableLook: What do you find?
                                - Cable unhooked
                                    = trunkCable: Trunk lever cable unhooked
                                - Cable hooked in, lever stiff
                                    = trunkStiff: Trunk latch dirty or stiff
                                - None of these
                                    = none: Cause not found
                          - The key doesn’t open the lid
                              > trunkTrimRod (see above)
              - No
                  trunkDoors: Do the doors lock?
                    - Yes
                        [trunkTrimPower: run removeTrunkTrim]
                        trunkPower: Does the test light flash?
                          - Yes
                              trunkDirect: What does the actuator do?
                                - Pulls firmly
                                    = trunkPlug: Trunk actuator plug dirty or loose
                                - Silent or weak
                                    = trunkActuator: Trunk lock actuator worn
                          - No
                              trunkSignal: Does the test light flash?
                                - Yes
                                    = trunkRelay: Trunk lid opener relay faulty
                                - No
                                    = trunkWire: No signal at the trunk relay
                    - No
                        > lockSwitch (see above)
        - It pops up
            = trunkStiff: Trunk latch dirty or stiff
        - It’s shut and won’t open
            > trunkKey (see above)
  - Both doors and the remote’s trunk button
      > lockFuse (see above)
```

## Answers that lead to each end

- **normal** (Locks work normally): repeat: “Never”
- **trunkWorks** (Trunk lock works): trunkKey: “Lid opens”
- **trunkLeverOff** (Trunk lever was switched off): trunkLeverOn: “Yes”
- **stiffLatch_p** (Passenger’s latch stiff): knob_p: “Stiff, or it sticks halfway”
- **looseCable_p** (Passenger’s lock cable off): knob_p: “Loose, and the door doesn’t lock”
- **badConnector_p** (Passenger’s door connector dirty or loose): plugHinge_p: “Loose, wet or corroded”
- **badConnectorOpen_p** (Passenger’s door connector faulty): plugBody_p: “Loose, wet or corroded”
- **moduleDeadDoor_p** (No output to the passenger’s door): moduleOut_p: “On one of them only”; moduleOut_p: “Never”
- **brokenWire_p** (Passenger’s door wire broken): plugHinge_p: “Tight and clean”; moduleOut_p: “On lock and on unlock”
- **loosePlug_p** (Passenger’s lock plug dirty or loose): plug_p: “Loose, dirty or corroded”; direct_p: “Locks and unlocks firmly”
- **wornActuator_p** (Passenger’s lock actuator worn): direct_p: “Silent, weak or one way only”
- **stiffKey_p** (Passenger’s key cylinder stiff): keyPassenger: “The key is hard to turn”
- **keySwitch_p** (Passenger’s key cylinder switch faulty): keyOhms_p: “One or more are wrong”
- **stiffLatch_d** (Driver’s latch stiff): knob_d: “Stiff, or it sticks halfway”
- **looseCable_d** (Driver’s lock cable off): knob_d: “Loose, and the door doesn’t lock”
- **badConnector_d** (Driver’s door connector dirty or loose): plugHinge_d: “Loose, wet or corroded”
- **badConnectorOpen_d** (Driver’s door connector faulty): plugBody_d: “Loose, wet or corroded”
- **moduleDeadDoor_d** (No output to the driver’s door): moduleOut_d: “On one of them only”; moduleOut_d: “Never”
- **brokenWire_d** (Driver’s door wire broken): plugHinge_d: “Tight and clean”; moduleOut_d: “On lock and on unlock”
- **loosePlug_d** (Driver’s lock plug dirty or loose): plug_d: “Loose, dirty or corroded”; direct_d: “Locks and unlocks firmly”
- **wornActuator_d** (Driver’s lock actuator worn): direct_d: “Silent, weak or one way only”
- **stiffKey_d** (Driver’s key cylinder stiff): keyDriver: “The key is hard to turn”
- **keySwitch_d** (Driver’s key cylinder switch faulty): keyOhms_d: “One or more are wrong”
- **moduleDead** (Lock control module faulty): moduleGround: “On at both”
- **moduleLoose** (Lock control module plug loose): modulePower: “Flickers when the plug is moved”
- **blownFuse** (D.LOCK fuse blown): lockFuse: “Blown”
- **shortWire** (Short circuit in the lock wiring): fuseAgain: “Blown”
- **noSupply** (No power or ground at the module): modulePower: “Off”; moduleGround: “Off at one or both”
- **remoteBattery** (Remote battery weak): spareRemote: “Yes”; spareRemote: “I have only one remote”
- **blownKeylessFuse** (ROOM or METER fuse blown): keylessFuse: “One is blown”
- **keyless** (Remote not recognized): keylessFuse: “Both are good”; blownKeylessFuse, not cured
- **badSwitch** (Door lock switch faulty): switchOhms: “One or more are wrong”
- **switchWire** (Switch wiring faulty): switchOhms: “The values are right”; keyOhms_p: “All three values are right”; keyOhms_d: “All three values are right”; keySwitch_p, not cured; keySwitch_d, not cured; badSwitch, not cured
- **trunkStiff** (Trunk latch dirty or stiff): trunkShut: “It pops up”; trunkCableLook: “Cable hooked in, lever stiff”; trunkRodLook: “Rod moves, lock is stiff”
- **trunkCable** (Trunk lever cable unhooked): trunkCableLook: “Cable unhooked”
- **trunkRod** (Trunk key rod loose): trunkRodLook: “Rod loose at one end”
- **trunkKeyStiff** (Trunk key cylinder stiff): trunkKey: “Key is hard to turn”
- **trunkPlug** (Trunk actuator plug dirty or loose): trunkDirect: “Pulls firmly”
- **trunkActuator** (Trunk lock actuator worn): trunkDirect: “Silent or weak”
- **trunkRelay** (Trunk lid opener relay faulty): trunkSignal: “Yes”
- **trunkWire** (No signal at the trunk relay): trunkSignal: “No”
- **none** (Cause not found): hinge_p: “In every position”; direct_p: “None of these”; hinge_d: “In every position”; direct_d: “None of these”; trunkCableLook: “None of these”; trunkOther: “No”; trunkRodLook: “None of these”; looseCable_p, not cured; badConnectorOpen_p, not cured; moduleDeadDoor_p, not cured; brokenWire_p, not cured; loosePlug_p, not cured; wornActuator_p, not cured; looseCable_d, not cured; badConnectorOpen_d, not cured; moduleDeadDoor_d, not cured; brokenWire_d, not cured; loosePlug_d, not cured; wornActuator_d, not cured; moduleDead, not cured; trunkStiff, not cured; trunkCable, not cured; trunkRod, not cured; trunkPlug, not cured; trunkActuator, not cured; trunkRelay, not cured
