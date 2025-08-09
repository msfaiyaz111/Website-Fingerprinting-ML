function app() {
  return {
    /* This is the main app object containing all the application state and methods. */
    // The following properties are used to store the state of the application

    // results of cache latency measurements
    latencyResults: null,
    // local collection of trace data
    traceData: [],
    // Local collection of heapmap images
    heatmaps: [],

    // Current status message
    status: "",
    // Is any worker running?
    isCollecting: false,
    // Is the status message an error?
    statusIsError: false,
    // Show trace data in the UI?
    showingTraces: false,

    // Collect latency data using warmup.js worker
    async collectLatencyData() {
      this.isCollecting = true;
      this.status = "Collecting latency data...";
      this.latencyResults = null;
      this.statusIsError = false;
      this.showingTraces = false;

      try {
        // Create a worker
        let worker = new Worker("warmup.js");

        // Start the measurement and wait for result
        const results = await new Promise((resolve) => {
          worker.onmessage = (e) => resolve(e.data);
          worker.postMessage("start");
          console.log("Worker started for latency data collection");
        });

        // Update results
        this.latencyResults = results;
        this.status = "Latency data collection complete!";

        // Terminate worker
        worker.terminate();
      } catch (error) {
        console.error("Error collecting latency data:", error);
        this.status = `Error: ${error.message}`;
        this.statusIsError = true;
      } finally {
        this.isCollecting = false;
      }
    },

    // Collect trace data using worker.js and send to backend
    // In your index.js
    async collectTraceData() {
      this.isCollecting = true;
      this.status = "Collecting trace data...";
      this.statusIsError = false;

      try {
        // Create a worker
        let worker = new Worker("worker.js");

        // Start the measurement and wait for result
        const { trace, error } = await new Promise((resolve) => {
          worker.onmessage = (e) => resolve(e.data);
          worker.postMessage("start");
        });

        if (error) throw new Error(error);

        // Add to local trace data
        this.traceData.push(trace);

        // Send to backend for heatmap generation
        const response = await fetch("/collect_trace", {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({ trace }),
        });

        if (!response.ok) throw new Error("Failed to send trace to backend");

        // Get the heatmap image URL
        const result = await response.json();
        this.heatmaps.push(result.heatmapUrl);
        this.status = "Trace collection complete!";

        // Terminate worker
        worker.terminate();
      } catch (error) {
        console.error("Error collecting trace data:", error);
        this.status = `Error: ${error.message}`;
        this.statusIsError = true;
      } finally {
        this.isCollecting = false;
      }
    },

    async sendTraceData(sweepCounts) {
      try {
        const response = await fetch("/collect_trace", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ sweepCounts: sweepCounts }),
        });

        const result = await response.json();
        if (result.success) {
          this.heatmap = result.heatmap; // Store the heatmap image base64 data
          console.log("Trace data sent successfully.");
        } else {
          console.error("Failed to send trace data.");
        }
      } catch (error) {
        console.error("Error sending trace data:", error);
      }
    },
    async monitorTraceCompletion(timeout = 30000) {
      const startTime = Date.now();

      while (Date.now() - startTime < timeout) {
        try {
          const response = await fetch(`${API_BASE_URL}/check_trace_status`);
          const data = await response.json();

          if (data.complete) {
            return data.trace;
          }

          // Update status from backend if available
          if (data.status) {
            this.status = data.status;
          }

          await new Promise((resolve) =>
            setTimeout(resolve, TRACE_STATUS_CHECK_INTERVAL)
          );
        } catch (error) {
          console.warn("Status check error:", error);
          await new Promise((resolve) =>
            setTimeout(resolve, TRACE_STATUS_CHECK_INTERVAL)
          );
        }
      }
      return null;
    },
    updateHeatmapDisplay(traceData) {
      // Generate or fetch heatmap image
      fetch(`${API_BASE_URL}/generate_heatmap`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ trace: traceData }),
      })
        .then((response) => response.json())
        .then((data) => {
          if (data.heatmapUrl) {
            this.heatmaps.unshift({
              // Add to beginning of array
              url: data.heatmapUrl,
              timestamp: new Date().toISOString(),
              website: this.currentWebsite,
            });
          }
        })
        .catch((error) => console.error("Heatmap error:", error));
    },

    // Download the trace data as JSON (array of arrays format for ML)
    async downloadTraces() {
      this.status = "Downloading traces...";
      this.statusIsError = false;

      try {
        // Fetch all traces from backend
        const response = await fetch("/api/get_traces");
        if (!response.ok) throw new Error("Failed to fetch traces");

        const data = await response.json();
        const traces = data.traces || [];

        // Create download link
        const blob = new Blob([JSON.stringify(traces)], {
          type: "application/json",
        });
        const url = URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = "traces.json";
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);

        this.status = "Traces downloaded successfully!";
      } catch (error) {
        console.error("Error downloading traces:", error);
        this.status = `Error: ${error.message}`;
        this.statusIsError = true;
      }
    },

    // Clear all results from the server
    async clearResults() {
      this.status = "Clearing results...";
      this.statusIsError = false;

      try {
        const response = await fetch("/api/clear_results", {
          method: "POST",
        });

        if (!response.ok) throw new Error("Failed to clear results");

        // Clear local state
        this.traceData = [];
        this.heatmaps = [];
        this.latencyResults = null;

        this.status = "Results cleared successfully!";
      } catch (error) {
        console.error("Error clearing results:", error);
        this.status = `Error: ${error.message}`;
        this.statusIsError = true;
      }
    },
  };
}
