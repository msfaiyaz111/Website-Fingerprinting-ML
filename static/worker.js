/* Find the cache line size by running `getconf -a | grep CACHE` */
const LINESIZE = 64;
/* Find the L3 size by running `getconf -a | grep CACHE` */
const LLCSIZE = 16 * 1024 * 1024;
/* Collect traces for 10 seconds; you can vary this */
const TIME = 10000;
/* Collect traces every 10ms; you can vary this */
const P = 10;

function sweep(P) {
  try {
    // Allocate a buffer of size LLCSIZE
    const bufferSize = LLCSIZE;
    const buffer = new ArrayBuffer(bufferSize);
    const view = new Uint8Array(buffer);

    // Calculate number of cache lines in the buffer
    const numLines = Math.floor(bufferSize / LINESIZE);

    // Calculate number of time windows (K)
    const K = Math.floor(TIME / P);
    const sweepCounts = new Array(K).fill(0);

    for (let window = 0; window < K; window++) {
      const startTime = performance.now();
      let endTime = startTime;
      let count = 0;

      // Count how many sweeps we can do in P milliseconds
      while (endTime - startTime < P) {
        // Access each cache line in the buffer
        for (let line = 0; line < numLines; line++) {
          // Access one byte per cache line
          const offset = line * LINESIZE;
          view[offset] = (view[offset] + 1) % 256;
        }
        count++;
        endTime = performance.now();
      }

      sweepCounts[window] = count;
    }

    return sweepCounts;
  } catch (error) {
    console.error("Error in sweep:", error);
    return null;
  }
}

self.addEventListener("message", function (e) {
  if (e.data === "start") {
    try {
      const trace = sweep(P);
      self.postMessage({ trace });
    } catch (error) {
      self.postMessage({ error: error.message });
    }
  }
});