const form = document.getElementById("booking");
const dateInput = form.querySelector('[name="date"]');
const timeSelect = form.querySelector('[name="time"]');
const status = document.getElementById("slot-status");
let latest = 0;

async function refresh() {
  if (!dateInput.value) return;
  const request = ++latest;
  status.textContent = "Checking free times…";
  try {
    const response = await fetch(`${form.dataset.slots}?date=${encodeURIComponent(dateInput.value)}`);
    if (!response.ok) throw new Error(response.status);
    const { times } = await response.json();
    if (request !== latest) return; // the date changed while we were waiting
    for (const option of timeSelect.options) {
      option.disabled = !times.includes(option.value);
      option.hidden = option.disabled;
    }
    if (times.length && !times.includes(timeSelect.value)) timeSelect.value = times[0];
    if (!times.length) timeSelect.value = "";
    status.textContent = times.length ? `${times.length} times free.` : "Fully booked. Try another date.";
  } catch {
    status.textContent = "Could not check times. You can still send your request.";
  }
}

dateInput.addEventListener("change", refresh);
refresh();
