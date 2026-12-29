"""Order in which the shadows are baked. Parts that come off in the jobs are baked in later passes, so that what sits under them isn't black once they are gone:
a group is baked with all groups after it hidden. So what comes off last stands first.   split(objects) -> [the rest, group, group, ...]"""
LATE=[('water_pump','water_pump_gasket','water_pump_seal','water_pump_bolts','water_inlet_gasket','water_inlet_o_ring','timing_backplate'),
 ('timing_belt','timing_tensioner','timing_idler','cam_sprocket','crank_sprocket','water_inlet_pipe','valve_cover_gasket'),
 ('timing_cover','crank_pulley','crank_sensor','crank_sensor_plate','water_pump_pulley','valve_cover','ignition_coils'),
 ('oil_filter','oil_drain_plug','oil_drain_washer','dipstick','gearbox_fill_plug','gearbox_drain_plug'),
 ('air_hose_1','radiator_cap','brake_reservoir_cap','throttle_body_hose','bypass_hose','bypass_clamp','power_steering_belt'),
 ('tape','alternator_belt')]
def split(objs):
    """each object goes to the group with the longest name that its own name starts with"""
    G=[[] for _ in range(len(LATE)+1)]
    for o in objs:G[max(((len(p),k+1) for k,L in enumerate(LATE) for p in L if o.name.startswith(p)),default=(0,0))[1]].append(o)
    return G
