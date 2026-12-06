"use strict";

const masks = {
  U: [6, [1], []], V: [24, [1, 5, 7, 11], []],
  A0: [60, [1, 11, 19, 29], []], A1: [60, [7, 13, 17, 23], []],
  C0: [120, [1, 59], [11, 19, 29, 31, 41, 49]],
  C1: [120, [13, 47], [7, 17, 23, 37, 43, 53]],
  S0: [84, [1, 41], [13, 29]], S1: [84, [], [5, 19, 23, 37]],
  S2: [84, [], [11, 17, 25, 31]]
};
const actions = {
  U: [["U", -1], ["U", 1]], V: [["V", 1], ["V", -1]],
  A0: [["A0", 1], ["A1", -1]], A1: [["A1", 1], ["A0", 1]],
  C0: [["C0", -1], ["C1", -1]], C1: [["C1", -1], ["C0", 1]],
  S0: [["S1", -1], ["S0", -1]], S1: [["S2", 1], ["S1", -1]],
  S2: [["S0", -1], ["S2", -1]]
};
function weight(name, n) {
  const [period, plus, minus] = masks[name];
  const r = n % period;
  if (r > period / 2) return -weight(name, period - r);
  return Number(plus.includes(r)) - Number(minus.includes(r));
}
let checks = 0;
for (const [name, [period]] of Object.entries(masks)) {
  for (const [i, p] of [11, 13].entries()) {
    const [other, sign] = actions[name][i];
    for (let n = 0; n < period; n++) {
      if (weight(name, p*n) !== sign*weight(other, n))
        throw Error(`Incorrect pullback: ${name}, p=${p}, n=${n}`);
      checks++;
    }
  }
}
for (const [name, p, power, sign] of [
  ["A0", 13, 2, -1], ["A1", 13, 4, 1], ["C1", 13, 2, -1], ["S0", 11, 3, 1]
]) {
  for (let n = 0; n < masks[name][0]; n++) {
    if (weight(name, (p**power)*n) !== sign*weight(name, n))
      throw Error(`Incorrect repeated action: ${name}, p=${p}, power=${power}, n=${n}`);
    checks++;
  }
}
console.log(`${checks} exact period assertions passed.`);
