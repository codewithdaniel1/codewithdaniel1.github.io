async function renderContributionCalendar() {
  const response = await fetch("assets/github-contributions.json");
  if (!response.ok) return;
  const { start, counts, levels } = await response.json();

  const calendar = document.querySelector(".github-contributions");
  const grid = calendar.querySelector(".contribution-grid");
  const days = document.createDocumentFragment();
  const first = new Date(`${start}T00:00:00Z`);
  const offset = first.getUTCDay();
  const months = new Intl.DateTimeFormat("en", { month: "short", timeZone: "UTC" });
  const dates = new Intl.DateTimeFormat("en", { dateStyle: "long", timeZone: "UTC" });
  grid.style.setProperty("--weeks", Math.ceil((offset + counts.length) / 7));

  for (const [label, row] of [["Mon", 3], ["Wed", 5], ["Fri", 7]]) {
    const weekday = document.createElement("span");
    weekday.textContent = label;
    weekday.style.gridRow = row;
    weekday.style.gridColumn = 1;
    days.append(weekday);
  }

  counts.forEach((count, index) => {
    const day = new Date(first);
    day.setUTCDate(first.getUTCDate() + index);
    const column = Math.floor((offset + index) / 7) + 2;

    if (day.getUTCDate() === 1 || (index === 0 && day.getUTCDate() <= 14)) {
      const month = document.createElement("span");
      month.textContent = months.format(day);
      month.style.gridRow = 1;
      month.style.gridColumn = column;
      days.append(month);
    }

    const cell = document.createElement("div");
    cell.className = "contribution-day";
    cell.dataset.level = levels[index];
    cell.style.gridColumn = column;
    cell.style.gridRow = day.getUTCDay() + 2;
    cell.title = `${count} ${count === 1 ? "contribution" : "contributions"} on ${dates.format(day)}`;
    days.append(cell);
  });

  const total = counts.reduce((sum, count) => sum + count, 0);
  calendar.querySelector(".contribution-summary").textContent =
    `${total.toLocaleString("en-US")} GitHub contributions in the last year`;
  grid.append(days);
  calendar.hidden = false;
}

renderContributionCalendar().catch(() => {
  // Keep the calendar hidden if its data cannot be loaded.
});
