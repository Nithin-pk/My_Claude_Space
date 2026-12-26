// Tracks finished sets and rest time. Everything is saved on this device only.
const PROGRESS_KEY = "workout-progress";
const TIMER_KEY = "rest-timer";
const PROGRESS_LASTS_MS = 12 * 60 * 60 * 1000;
const FINISHED_SHOWS_MS = 10000;

// Storage can be blocked, for example in some private windows. Keep working without it.
const memory = {};

function load(key) {
  try {
    return JSON.parse(localStorage.getItem(key));
  } catch {
    return memory[key] ?? null;
  }
}

function save(key, value) {
  memory[key] = value;
  try {
    if (value === null) localStorage.removeItem(key);
    else localStorage.setItem(key, JSON.stringify(value));
  } catch {
    // The value stays in memory until the page closes.
  }
}

// --- Finished sets ---

function finishedSets() {
  const progress = load(PROGRESS_KEY);
  const fresh = progress?.sets && Date.now() - progress.updated < PROGRESS_LASTS_MS;
  return fresh ? progress.sets : {};
}

function setFinished(changes) {
  save(PROGRESS_KEY, { updated: Date.now(), sets: { ...finishedSets(), ...changes } });
  renderProgress();
}

const workouts = [...document.querySelectorAll("[data-workout]")].map((card) => ({
  ticks: [...card.querySelectorAll("[data-tick]")],
  progress: card.querySelector("[data-progress]"),
  clear: card.querySelector("[data-clear]"),
}));
const tracker = document.querySelector("[data-tracker]");
const setButtons = tracker ? [...tracker.querySelectorAll("[data-set]")] : [];

function renderProgress() {
  const finished = finishedSets();

  workouts.forEach(({ ticks, progress, clear }) => {
    let done = 0;
    let started = false;
    ticks.forEach((tick) => {
      const sets = finished[tick.dataset.tick] ?? 0;
      const total = Number(tick.dataset.sets);
      const isDone = sets >= total;
      done += isDone;
      started ||= sets > 0;
      tick.hidden = false;
      tick.setAttribute("aria-pressed", String(isDone));
      tick.closest("li").classList.toggle("is-done", isDone);
      const partial = tick.closest("li").querySelector("[data-partial]");
      partial.hidden = isDone || sets === 0;
      partial.textContent = `${sets} of ${total} sets done`;
    });
    progress.textContent = `${done} of ${ticks.length} done`;
    clear.hidden = !started;
  });

  if (tracker) {
    const sets = finished[tracker.dataset.tracker] ?? 0;
    tracker.hidden = false;
    setButtons.forEach((button) => {
      button.setAttribute("aria-pressed", String(Number(button.dataset.set) <= sets));
    });
    tracker.querySelector("[data-tracker-status]").textContent =
      sets >= setButtons.length ? "Exercise done. Nice work!" : `${sets} of ${setButtons.length} sets done`;
  }
}

workouts.forEach(({ ticks, clear }) => {
  ticks.forEach((tick) => {
    tick.addEventListener("click", () => {
      const isDone = tick.getAttribute("aria-pressed") === "true";
      setFinished({ [tick.dataset.tick]: isDone ? 0 : Number(tick.dataset.sets) });
    });
  });
  clear.addEventListener("click", () => {
    setFinished(Object.fromEntries(ticks.map((tick) => [tick.dataset.tick, 0])));
    ticks[0].focus();
  });
});

setButtons.forEach((button) => {
  button.addEventListener("click", () => {
    const set = Number(button.dataset.set);
    const undo = button.getAttribute("aria-pressed") === "true";
    setFinished({ [tracker.dataset.tracker]: undo ? set - 1 : set });
    if (undo) return;
    if (set < setButtons.length) {
      startRest();
    } else {
      save(TIMER_KEY, null);
      renderTimer();
    }
  });
});

// --- Rest timer ---

const timerBar = document.querySelector("[data-rest-timer]");
const timerLabel = timerBar.querySelector("[data-timer-label]");
const timerTime = timerBar.querySelector("[data-timer-time]");
const timerNews = document.querySelector("[data-timer-news]");
const pauseButton = timerBar.querySelector("[data-timer-pause]");
const addButton = timerBar.querySelector("[data-timer-add]");
const closeButton = timerBar.querySelector("[data-timer-close]");
let audio = null;
let wakeLock = null;

function readTimer() {
  return load(TIMER_KEY);
}

function timeLeft(timer) {
  return timer.pausedWith ?? timer.endsAt - Date.now();
}

// Browsers only allow sound after a tap, so prepare it on the first one.
function prepareSound() {
  const AudioContext = window.AudioContext ?? window.webkitAudioContext;
  if (!AudioContext) return;
  audio ??= new AudioContext();
  if (audio.state === "suspended") audio.resume().catch(() => {});
}

function playAlert() {
  navigator.vibrate?.([200, 100, 200]);
  if (audio?.state !== "running") return;
  [0, 0.3, 0.6].forEach((delay) => {
    const tone = audio.createOscillator();
    const volume = audio.createGain();
    const start = audio.currentTime + delay;
    tone.frequency.value = 880;
    volume.gain.setValueAtTime(0.25, start);
    volume.gain.exponentialRampToValueAtTime(0.001, start + 0.2);
    tone.connect(volume).connect(audio.destination);
    tone.start(start);
    tone.stop(start + 0.2);
  });
}

// Keep the screen on while resting, where the browser supports it.
async function updateWakeLock(needed) {
  if (!needed) {
    wakeLock?.release().catch(() => {});
    wakeLock = null;
  } else if (!wakeLock && document.visibilityState === "visible" && navigator.wakeLock) {
    wakeLock = "requested";
    try {
      const lock = await navigator.wakeLock.request("screen");
      lock.addEventListener("release", () => {
        if (wakeLock === lock) wakeLock = null;
      });
      if (wakeLock === "requested") wakeLock = lock;
      else lock.release().catch(() => {});
    } catch {
      wakeLock = { release: async () => {} };
    }
  }
}

function startRest() {
  const seconds = Number(tracker.dataset.rest);
  save(TIMER_KEY, { endsAt: Date.now() + seconds * 1000, pausedWith: null, alerted: false });
  timerNews.textContent = `Rest started: ${seconds} seconds`;
  renderTimer();
}

function renderTimer() {
  const timer = readTimer();
  const left = timer ? timeLeft(timer) : -Infinity;
  if (!timer || left < -FINISHED_SHOWS_MS) {
    if (timer) save(TIMER_KEY, null);
    timerBar.hidden = true;
    document.body.classList.remove("has-timer");
    updateWakeLock(false);
    return;
  }

  const finished = left <= 0;
  const paused = timer.pausedWith !== null;
  if (finished && !timer.alerted) {
    save(TIMER_KEY, { ...timer, alerted: true });
    timerNews.textContent = "Rest over. Start your next set.";
    playAlert();
  }

  const seconds = Math.max(0, Math.ceil(left / 1000));
  timerBar.hidden = false;
  document.body.classList.add("has-timer");
  timerBar.classList.toggle("is-finished", finished);
  timerLabel.textContent = finished ? "Rest over. Start your next set." : paused ? "Rest paused" : "Rest";
  timerTime.textContent = `${Math.floor(seconds / 60)}:${String(seconds % 60).padStart(2, "0")}`;
  pauseButton.textContent = paused ? "Resume" : "Pause";
  pauseButton.hidden = finished;
  addButton.hidden = finished;
  closeButton.textContent = finished ? "Close" : "Skip";
  updateWakeLock(!finished && !paused);
}

tracker?.querySelector("[data-start-rest]").addEventListener("click", startRest);

pauseButton.addEventListener("click", () => {
  const timer = readTimer();
  if (!timer) return;
  const left = timeLeft(timer);
  save(
    TIMER_KEY,
    timer.pausedWith === null
      ? { ...timer, pausedWith: Math.max(left, 1) }
      : { ...timer, pausedWith: null, endsAt: Date.now() + left },
  );
  renderTimer();
});

addButton.addEventListener("click", () => {
  const timer = readTimer();
  if (!timer) return;
  save(
    TIMER_KEY,
    timer.pausedWith === null
      ? { ...timer, endsAt: timer.endsAt + 15000 }
      : { ...timer, pausedWith: timer.pausedWith + 15000 },
  );
  renderTimer();
});

closeButton.addEventListener("click", () => {
  save(TIMER_KEY, null);
  renderTimer();
});

function renderAll() {
  renderProgress();
  renderTimer();
}

document.addEventListener("click", prepareSound, { capture: true });
document.addEventListener("visibilitychange", renderAll);
window.addEventListener("pageshow", renderAll);
window.addEventListener("storage", renderAll);
setInterval(renderTimer, 250);
renderAll();
