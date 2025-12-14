const files = {
  passing: 'data/passing_leaders.csv',
  rushing: 'data/rushing_leaders.csv',
  receiving: 'data/receiving_leaders.csv',
  sacks: 'data/sacks_leaders.csv',
  interceptions: 'data/interceptions_leaders.csv'
};


const select = document.getElementById('categorySelect');
const container = document.getElementById('tableContainer');

function fetchCSV(path) {
  return fetch(path).then(r => r.text());
}

function parseCSV(text) {
  const lines = text.trim().split('\n');
  const rows = lines.slice(1).map(r => {
    const parts = r.split(',');
    return { Player: parts[0], Yds: +parts[1] };
  });
  return rows;
}

function drawTable(data) {
  let html = '<table><tr><th>#</th><th>Player</th><th>Yds</th></tr>';
  data.sort((a,b) => b.Yds - a.Yds).forEach((r,i) => {
    html += `<tr><td>${i+1}</td><td>${r.Player}</td><td>${r.Yds.toLocaleString()}</td></tr>`;
  });
  html += '</table>';
  container.innerHTML = html;
}

function loadCategory(cat) {
  fetchCSV(files[cat])
    .then(txt => {
      const rows = parseCSV(txt);
      drawTable(rows);
    })
    .catch(err => container.innerHTML = `<p>${err}</p>`);
}

select.addEventListener('change', () => loadCategory(select.value));
loadCategory(select.value);
