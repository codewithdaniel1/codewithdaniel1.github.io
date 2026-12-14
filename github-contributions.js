const contributionSnapshot = "assets/github-contributions.json";
const publishedContributionSnapshot = new URL(contributionSnapshot, "https://codewithdaniel1.github.io/");

async function fetchContributionCalendar(url, options) {
  const response = await fetch(url, { cache: "no-cache", ...options });
  if (!response.ok) throw new Error("Contribution calendar unavailable");
  const data = await response.json();
  if (!data.start || !Array.isArray(data.counts) || !data.counts.length ||
      !Array.isArray(data.levels) || data.counts.length !== data.levels.length) {
    throw new Error("Invalid contribution calendar");
  }
  return data;
}

async function loadContributionCalendar() {
  if (window.location.origin !== publishedContributionSnapshot.origin) {
    try {
      return await fetchContributionCalendar(
        publishedContributionSnapshot,
        { credentials: "omit", signal: AbortSignal.timeout(6000) },
      );
    } catch {
      // Use the checkout's snapshot when the deployed data is unavailable.
    }
  }
  return fetchContributionCalendar(contributionSnapshot);
}

async function renderContributionCalendar() {
  const { start, counts, levels } = await loadContributionCalendar();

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
