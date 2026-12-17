const form = document.getElementById("booking");
const dateInput = form.querySelector('[name="date"]');
const timeSelect = form.querySelector('[name="time"]');
const days = document.getElementById("days");
const times = document.getElementById("times");
const status = document.getElementById("slot-status");
let latest = 0;

function chip(container, label, pressed, onClick) {
  const button = document.createElement("button");
  button.type = "button"; // must not submit the form
  button.className = "pick";
  button.innerHTML = label;
  button.setAttribute("aria-pressed", pressed);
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
    });
    day.setUTCDate(day.getUTCDate() + 1);
  }
}

function drawTimes(free) {
  times.replaceChildren();
  if (!free.includes(timeSelect.value)) timeSelect.value = free[0] ?? "";
  for (const value of free) {
    chip(times, value, value === timeSelect.value, () => {
      timeSelect.value = value;
      drawTimes(free);
    });
  }
}

async function refresh() {
  drawDays();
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
dateInput.addEventListener("change", refresh);
refresh();
