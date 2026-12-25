// Fixture-only route, invoked after genuine paid state and native gate
// verification by the existing full quest acceptance runner. Input is
// the runner's actual physical walk + artRecord implementation, not a
// new camera system. No teleports, FOV changes or story injections.
export async function captureHallArt({walk,artRecord}) {
  await artRecord('ration-counter',-4,-12.1,-4,-16.25);
  await artRecord('ration-counter-wide',-4,-9.6,-4,-16.25);
  await walk(-4,-13.3);
  await artRecord('hall-oath-wide',-7.65,-13.7,-7.65,-27.6);
  // Return around the original west toolbox/physical furniture.
  await walk(-4,-13.3);
  await walk(0,-12.5);
  await artRecord('hall-utility-wide',7.72,-13.7,7.72,-27.6);
  await walk(0,-12.5);
  await walk(0,-11);
  await artRecord('ration-receive-wide',10.5,-10.35,14.65,-12.45);
  await walk(12,-10.2);
  await artRecord('ration-receive',13.5,-10.1,14.65,-12.45);
  await walk(11.3,-10.1);await walk(11.3,-15);
  await artRecord('ration-return-wide',11.3,-15,14.65,-20.85);
  await artRecord('ration-return',13.6,-18.5,14.65,-20.85);
  await walk(10,-17);await walk(0,-18);
  await artRecord('hall-thermal-wide',-5,-19,-17.4,-19.6);
  await walk(0,-18);
  await artRecord('ration-vent-wide',-11.6,-19,-16.78,-19);
  await walk(-12.2,-19);
  await artRecord('ration-vent',-14.2,-18.8,-16.78,-19);
  await walk(-11,-22);await walk(0,-23.2);
  await artRecord('ration-exit-wide',0,-19.3,0,-27);
  await artRecord('ration-exit',0,-23.2,0,-27);
}
