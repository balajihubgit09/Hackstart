const filters = document.querySelector("#filters");
if (filters) {
  const search = document.querySelector("#student-search");
  const attendance = document.querySelector("#attendance");
  const rows = [...document.querySelectorAll("tbody tr[data-status]")];
  function filterStudents() {
    const query = search.value.trim().toLowerCase();
    let visible = 0;
    for (const row of rows) {
      const identity = row.querySelector(".identity").innerText.toLowerCase();
      row.hidden = !identity.includes(query) ||
        (attendance.value !== "" && row.dataset.status !== attendance.value);
      if (!row.hidden) visible++;
    }
    document.querySelector("#no-match").hidden = visible > 0;
  }
  filters.hidden = false;
  search.addEventListener("input", filterStudents);
  attendance.addEventListener("change", filterStudents);
}
