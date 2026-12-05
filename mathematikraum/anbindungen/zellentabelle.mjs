import { pathToFileURL } from 'node:url';

const { MODEL_ID, step3x3 } = await import(pathToFileURL(process.argv[2]).href);
const freeCellIndices = [0, 1, 3, 4];
const labels = Array.from({ length: 16 }, (_, world) => {
  const initial = freeCellIndices.reduce(
    (state, cell, feature) => state | (((world >> feature) & 1) << cell), 0);
  return (step3x3(step3x3(initial)) >> 1) & 1;
});
console.log(JSON.stringify({modelId: MODEL_ID, freeCellIndices, labels}));
