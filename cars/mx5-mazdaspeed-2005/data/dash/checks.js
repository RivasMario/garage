// Goes into data/checks.js: the versions of the center panel job.
const dashFirst = ['disconnectBattery', 'removeWindowSwitch', 'removeConsole', 'removeCenterPanel'], dashLast = ['refitConsole', 'fitWindowSwitch', 'connectBattery'];
export default {
  centerPanel: {
    ask: 'What do you want to do?',
    ends: {
      factory: { name: 'Fit a factory panel', installs: 'centerPanel/factory', part: 'dash_center_panel_cut', parts: ['dash_center_panel', 'dash_airbag_switch', 'dash_lighter_socket', 'dash_heater_covers'],
        procedures: [...dashFirst, 'removeTransceiver', 'inspectAirbagPlug', 'fitHeaterCovers', 'buildCenterPanel', 'fitCenterPanel', ...dashLast, 'checkAirbagSwitch'] },
      measure: { name: 'Measure for a printed insert', part: 'dash_center_panel_cut', parts: [],
        procedures: ['measureConsoleGap', ...dashFirst, 'measureCenterPanel', 'refitCutPanel', ...dashLast] },
    },
  },
};
