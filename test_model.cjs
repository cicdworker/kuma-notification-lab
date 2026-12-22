// Run the exact local model embedded in the offline page.
"use strict";
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const page = fs.readFileSync(path.join(__dirname, "kuma-lab.html"), "utf8");
const model = page.split('<script id="model">')[1].split('</script>')[0];
const { simulate, presets } = vm.runInNewContext(model + "\n({ simulate, presets })", {}, {timeout: 1200});
assert.deepEqual(Array.from(presets, cfg => simulate(cfg).events.length), [2, 0, 0, 4]);
assert.doesNotMatch(page, /\b(fetch|WebSocket|XMLHttpRequest|sendBeacon|localStorage|document\.cookie)\b|<(iframe|form|link|img)\b|\bsrc=/i);
assert.match(page, /default-src 'none'/);
assert.throws(() => simulate({...presets[0], gap: 0}));
let tested = 0;
for(const code of [200, 503]) for(const gap of [30,60]) {
  for(const retries of [0,1,2]) for(let duration=10;duration<=200;duration+=5) {
    const {events, rows} = simulate({code,gap,retries,duration});
    const end = 10 + duration;
    const down = (1 + retries) * gap;
    const up = Math.ceil(end/gap) * gap;
    assert.equal(rows.length, 300/gap+1);
    for(const kind of ["http","word"]) {
      const affected = code===503 || kind==="word";
      const expected = affected && down<end ? [[down,"down"],[up,"ok"]] : [];
      assert.deepEqual(Array.from(events).filter(e=>e.key===kind).map(e=>[e.sec,e.type]),expected);
      for (const row of rows) {
        const bad = affected && row.sec>=10 && row.sec<end;
        assert.equal(row[kind], !bad ? "ok" : row.sec>=down ? "down" : "pending");
      }
    }
    tested++;
  }
}
assert.equal(tested,468);
console.log("PASS",tested,"combinations, including exact recovery boundaries");
