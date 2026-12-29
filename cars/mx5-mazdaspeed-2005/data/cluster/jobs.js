// Goes into data/jobs.js. disconnectBattery and connectBattery are the shared procedures.
// `part` is the cluster that is on the car, so the job page shows the car as it is now.
export default {
  gaugeCluster: {
    name: 'Gauge cluster', area: 'cabin', files: ['cluster', 'dash'], shows: [], part: 'clusterOld', installs: 'gaugeCluster/mazdaspeed', parts: ['clusterNew'],
    view: { from: [3.6, 2.25, -15.55], at: [3.6, 0.45, -9.75] }, seeThrough: ['clusterSteeringWheel'],
    procedures: ['recordMileage', 'disconnectBattery', 'removeColumnCover', 'removeClusterHood', 'removeCluster', 'fitCluster', 'fitClusterHood', 'fitColumnCover', 'connectBattery', 'checkCluster'], was: { clusterOld: [3.6, 0.45, -9.67] },
  },
};
