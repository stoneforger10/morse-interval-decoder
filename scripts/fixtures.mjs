import fs from 'node:fs';

function wave(runs) {
  const data = Buffer.alloc(runs.reduce((sum, ticks) => sum + ticks, 6) * 80);
  let at = 3 * 40;
  for (const [index, ticks] of runs.entries()) {
    for (let sample = 0; sample < ticks * 40; sample++, at++) {
      const value = index % 2 === 0 ? Math.round(10_000 * Math.sin(Math.PI * 2 * 600 * sample / 8000)) : 0;
      data.writeInt16LE(value, at * 2);
    }
  }
  const header = Buffer.alloc(44);
  header.write('RIFF', 0);
  header.writeUInt32LE(data.length + 36, 4);
  header.write('WAVEfmt ', 8);
  header.writeUInt32LE(16, 16);
  header.writeUInt16LE(1, 20);
  header.writeUInt16LE(1, 22);
  header.writeUInt32LE(8000, 24);
  header.writeUInt32LE(16000, 28);
  header.writeUInt16LE(2, 32);
  header.writeUInt16LE(16, 34);
  header.write('data', 36);
  header.writeUInt32LE(data.length, 40);
  return Buffer.concat([header, data]);
}

// A (.-), then 7 (--...). A separate short specimen can be a dot or dash.
fs.writeFileSync('fixtures/a-seven.wav', wave([12, 12, 36, 84, 36, 12, 36, 12, 12, 12, 12, 12, 12]));
fs.writeFileSync('fixtures/single-pulse.wav', wave([24]));
