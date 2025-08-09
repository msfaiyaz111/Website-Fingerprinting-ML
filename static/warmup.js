/* Find the cache line size by running `getconf -a | grep CACHE` */
const LINESIZE = 64;

function readNlines(n) {
  /*
   * Implement this function to read n cache lines.
   * 1. Allocate a buffer of size n * LINESIZE.
   * 2. Read each cache line (read the buffer in steps of LINESIZE) 10 times.
   * 3. Collect total time taken in an array using `performance.now()`.
   * 4. Return the median of the time taken in milliseconds.
   */
  const bufferSize = n * LINESIZE;
  const buffer = new ArrayBuffer(bufferSize);
  const view = new Uint8Array(buffer);

  const measurements = [];

  // Run 10 iterations to get more stable measurements
  for (let iter = 0; iter < 10; iter++) {
    const start = performance.now();

    // Access each cache line
    for (let i = 0; i < bufferSize; i += LINESIZE) {
      // Force a read by accessing the value
      const value = view[i];
    }

    const end = performance.now();
    measurements.push(end - start);
  }

  // Calculate median
  measurements.sort((a, b) => a - b);
  const median =
    measurements.length % 2 === 0
      ? (measurements[measurements.length / 2 - 1] +
          measurements[measurements.length / 2]) /
        2
      : measurements[Math.floor(measurements.length / 2)];

  return median;
}

self.addEventListener("message", function (e) {
  if (e.data === "start") {
    const results = {};
    const nValues = [1, 10, 100, 1000, 10000, 100000, 1000000, 10000000];

    for (const n of nValues) {
      try {
        results[n] = readNlines(n);
      } catch (error) {
        console.error(`Failed for n=${n}:`, error);
        break;
      }
    }

    self.postMessage(results);
  }
});
