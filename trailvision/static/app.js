const $ = (selector) => document.querySelector(selector);
let currentSession;

function formatTime(seconds) {
  const minutes = Math.floor(seconds / 60);
  return `${String(minutes).padStart(2, "0")}:${(seconds % 60).toFixed(2).padStart(5, "0")}`;
}

function formatClock(seconds) {
  const minutes = Math.floor(seconds / 60);
  return `${minutes}:${String(Math.round(seconds % 60)).padStart(2, "0")}`;
}

function showToast(message) {
  const toast = $("#toast");
  toast.textContent = message;
  toast.classList.add("show");
  window.setTimeout(() => toast.classList.remove("show"), 2200);
}

function renderSummary(session) {
  $("#session-title").textContent = session.title;
  $("#session-meta").textContent = `${session.source_name} · ${formatClock(session.duration)} captured · local analysis`;
  const best = Math.min(...session.runs.map((run) => run.duration));
  const averageConfidence = session.events.reduce((sum, event) => sum + event.confidence, 0) / session.events.length;
  $("#metric-runs").textContent = session.runs.length;
  $("#metric-best").textContent = formatTime(best);
  $("#metric-delta").textContent = `${(Math.max(...session.runs.map((run) => run.duration)) - best).toFixed(2)}s lap spread`;
  $("#metric-confidence").textContent = `${(averageConfidence * 100).toFixed(1)}%`;
  $("#metric-evidence").textContent = session.detections.length;
  $("#footer-status").textContent = `${session.events.length} fused events · ${session.runs.length} accepted runs`;
}

function renderTimeline(session) {
  const scale = $("#timeline-scale");
  scale.innerHTML = Array.from({ length: 6 }, (_, index) => `<span>${formatClock(session.duration * index / 5)}</span>`).join("");
  const track = $("#timeline-track");
  track.innerHTML = "";
  for (const run of session.runs) {
    const window = document.createElement("div");
    window.className = "run-window";
    window.style.left = `${run.start_time / session.duration * 100}%`;
    window.style.width = `${run.duration / session.duration * 100}%`;
    track.append(window);
  }
  for (const event of session.events) {
    const marker = document.createElement("div");
    marker.className = `event-marker ${event.kind}`;
    marker.style.left = `${event.timestamp / session.duration * 100}%`;
    marker.textContent = event.kind === "start" ? "S" : "F";
    marker.title = `${event.kind} at ${formatClock(event.timestamp)}`;
    track.append(marker);
  }

  $("#event-list").innerHTML = session.events.map((event) => {
    const dots = event.contributors.map((item) => `<i class="${item.source}"></i>`).join("");
    const sources = [...new Set(event.contributors.map((item) => item.source))].join(" + ");
    return `<article class="event-item">
      <header><strong>${event.kind}</strong><time>${formatClock(event.timestamp)}</time></header>
      <p><span class="source-dots">${dots}</span>${sources} · ${(event.confidence * 100).toFixed(1)}%</p>
    </article>`;
  }).join("");
}

function renderRuns(session) {
  const best = Math.min(...session.runs.map((run) => run.duration));
  $("#run-list").innerHTML = session.runs.map((run, index) => {
    const delta = run.duration - best;
    const isBest = delta < 0.001;
    return `<article class="run-row ${isBest ? "best" : ""}">
      <span class="run-number">${String(index + 1).padStart(2, "0")}</span>
      <div><p>${run.trail_name}</p><small>${(run.confidence * 100).toFixed(1)}% confidence</small></div>
      <div class="run-time"><strong>${formatTime(run.duration)}</strong><small class="${isBest ? "" : "positive"}">${isBest ? "PERSONAL BEST" : `+${delta.toFixed(2)}s`}</small></div>
    </article>`;
  }).join("");
}

function makePath(samples, xValue, yValue) {
  return samples.map((sample, index) => `${index ? "L" : "M"}${xValue(sample).toFixed(2)},${yValue(sample).toFixed(2)}`).join(" ");
}

function svgElement(name, attributes) {
  const element = document.createElementNS("http://www.w3.org/2000/svg", name);
  Object.entries(attributes).forEach(([key, value]) => element.setAttribute(key, value));
  return element;
}

function renderTelemetry(session) {
  const svg = $("#telemetry-chart");
  svg.innerHTML = "";
  for (let index = 0; index <= 5; index += 1) {
    svg.append(svgElement("line", { x1: 0, y1: 20 + index * 44, x2: 1000, y2: 20 + index * 44, class: "chart-grid" }));
  }
  for (const run of session.runs) {
    svg.append(svgElement("rect", {
      x: run.start_time / session.duration * 1000,
      y: 0,
      width: run.duration / session.duration * 1000,
      height: 270,
      class: "chart-window",
    }));
  }
  const x = (sample) => sample.timestamp / session.duration * 1000;
  const speedY = (sample) => 245 - Math.min(sample.speed_kph / 38, 1) * 215;
  const motionY = (sample) => 245 - sample.visual_motion * 215;
  svg.append(svgElement("path", { d: makePath(session.telemetry, x, motionY), class: "chart-motion" }));
  svg.append(svgElement("path", { d: makePath(session.telemetry, x, speedY), class: "chart-speed" }));
  $("#chart-axis").innerHTML = Array.from({ length: 6 }, (_, index) => `<span>${formatClock(session.duration * index / 5)}</span>`).join("");
}

function renderEvidence(session) {
  const sources = ["voice", "imu", "vision"];
  const colors = { voice: "var(--lime)", imu: "var(--orange)", vision: "var(--blue)" };
  $("#evidence-health").innerHTML = sources.map((source) => {
    const detections = session.detections.filter((item) => item.source === source);
    const average = detections.reduce((sum, item) => sum + item.confidence, 0) / detections.length;
    return `<article class="evidence-source" style="--source-color:${colors[source]}">
      <header><span>${source.toUpperCase()} · ${detections.length} candidates</span><b>${(average * 100).toFixed(0)}%</b></header>
      <div class="health-bar"><i style="width:${average * 100}%"></i></div>
    </article>`;
  }).join("");
}

function render(session) {
  currentSession = session;
  renderSummary(session);
  renderTimeline(session);
  renderRuns(session);
  renderTelemetry(session);
  renderEvidence(session);
}

async function load() {
  const sessionsResponse = await fetch("/api/sessions");
  if (!sessionsResponse.ok) throw new Error("could not load sessions");
  const sessions = await sessionsResponse.json();
  const response = await fetch(`/api/sessions/${sessions[0].id}`);
  if (!response.ok) throw new Error("could not load session detail");
  render(await response.json());
}

$("#replay-button").addEventListener("click", async () => {
  const button = $("#replay-button");
  button.disabled = true;
  button.textContent = "Replaying…";
  const response = await fetch("/api/demo/reset", { method: "POST" });
  if (!response.ok) throw new Error("replay failed");
  await load();
  button.innerHTML = '<svg viewBox="0 0 24 24"><path d="m9 7 8 5-8 5V7Z" /></svg> Replay fusion';
  button.disabled = false;
  showToast("Fusion replayed from 17 raw candidates");
});

$("#export-button").addEventListener("click", () => {
  const blob = new Blob([JSON.stringify(currentSession, null, 2)], { type: "application/json" });
  const link = document.createElement("a");
  link.href = URL.createObjectURL(blob);
  link.download = `${currentSession.id}.json`;
  link.click();
  URL.revokeObjectURL(link.href);
  showToast("Replay package exported");
});

load().catch((error) => {
  console.error(error);
  $("#session-title").textContent = "Session unavailable";
  $("#session-meta").textContent = error.message;
});

