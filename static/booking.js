const form = document.getElementById("booking");
const dateInput = form.querySelector('[name="date"]');
const timeSelect = form.querySelector('[name="time"]');
const days = document.getElementById("days");
const times = document.getElementById("times");
const status = document.getElementById("slot-status");
let latest = 0;

function chip(container, label, pressed, onClick, options = {}) {
  const button = document.createElement("button");
  button.type = "button"; // must not submit the form
  button.className = "pick";
  button.innerHTML = label;
  button.dataset.value = options.value ?? "";
  button.setAttribute("aria-pressed", pressed);
  button.style.setProperty("--chip-delay", `${options.delay ?? 0}ms`);
  button.addEventListener("click", onClick);
  container.append(button);
}

function drawDays() {
  days.replaceChildren();
  const day = new Date(`${dateInput.min}T00:00:00Z`);
  for (let i = 0; i < 14; i++) {
    const value = day.toISOString().slice(0, 10);
    const name = day.toLocaleDateString("en-GB", { weekday: "short", timeZone: "UTC" });
    chip(days, `<small>${name}</small>${day.getUTCDate()}`, value === dateInput.value, () => {
      dateInput.value = value;
      refresh();
    }, { value, delay: Math.min(i, 10) * 18 });
    day.setUTCDate(day.getUTCDate() + 1);
  }
}

function syncDays() {
  for (const button of days.children) {
    button.setAttribute("aria-pressed", String(button.dataset.value === dateInput.value));
  }
}

function drawTimes(free) {
  times.replaceChildren();
  if (!free.includes(timeSelect.value)) timeSelect.value = free[0] ?? "";
  for (const [index, value] of free.entries()) {
    chip(times, value, value === timeSelect.value, () => {
      timeSelect.value = value;
      for (const button of times.children) {
        button.setAttribute("aria-pressed", String(button.dataset.value === value));
      }
    }, { value, delay: Math.min(index, 7) * 16 });
  }
}

async function refresh() {
  syncDays();
  const request = ++latest;
  times.replaceChildren();
  timeSelect.hidden = true;
  status.textContent = "Checking free times…";
  try {
    const response = await fetch(`${form.dataset.slots}?date=${encodeURIComponent(dateInput.value)}`);
    if (!response.ok) throw new Error(response.status);
    const data = await response.json();
    if (request !== latest) return; // the date changed while we were waiting
    drawTimes(data.times);
    status.textContent = data.times.length ? "" : "No free times. Try another date.";
  } catch {
    if (request !== latest) return;
    timeSelect.hidden = false;
    status.textContent = "Could not check times. Choose one from the list.";
  }
}

if (!dateInput.value) dateInput.value = dateInput.min;
drawDays();
dateInput.addEventListener("change", refresh);
refresh();
