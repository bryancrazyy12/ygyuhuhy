function criarGrafico(id, labels, valores, titulo, cores) {
  const ctx = document.getElementById(id);
  new Chart(ctx, {
    type: 'bar',
    data: {
      labels,
      datasets: [{
        label: titulo,
        data: valores,
        backgroundColor: cores
      }]
    },
    options: {
      responsive: true,
      plugins: {
        legend: { display: false }
      }
    }
  });
}

async function carregarDashboard() {
  const response = await fetch('/api/estatisticas');
  const stats = await response.json();

  document.getElementById('total').textContent = stats.total_denuncias;
  document.getElementById('acuracia').textContent = `${(stats.acuracia_simulada * 100).toFixed(2)}%`;

  const labelsCat = Object.keys(stats.por_categoria);
  const valoresCat = Object.values(stats.por_categoria);

  const labelsRisco = Object.keys(stats.por_risco);
  const valoresRisco = Object.values(stats.por_risco);

  criarGrafico(
    'grafico-categorias',
    labelsCat.length ? labelsCat : ['Sem dados'],
    valoresCat.length ? valoresCat : [0],
    'Categorias',
    ['#2563eb', '#16a34a', '#ca8a04', '#dc2626', '#9333ea']
  );

  criarGrafico(
    'grafico-riscos',
    labelsRisco.length ? labelsRisco : ['Sem dados'],
    valoresRisco.length ? valoresRisco : [0],
    'Riscos',
    ['#22c55e', '#f97316', '#ef4444']
  );
}

carregarDashboard();
