const form = document.getElementById('form-denuncia');
const btnGeo = document.getElementById('btn-geo');
const geoStatus = document.getElementById('geo-status');
const latInput = document.getElementById('latitude');
const lonInput = document.getElementById('longitude');
const relatorioBox = document.getElementById('resultado');
const relatorioTexto = document.getElementById('relatorio-texto');

const map = L.map('map').setView([-15.7801, -47.9292], 4);
L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
  attribution: '&copy; OpenStreetMap contributors'
}).addTo(map);

function corRisco(nivel) {
  if (nivel === 'Alto') return 'red';
  if (nivel === 'Médio') return 'orange';
  return 'green';
}

function formatarRelatorio(data) {
  return [
    `Tipo de problema: ${data.tipo_problema}`,
    `Probabilidade da IA: ${(data.probabilidade_ia * 100).toFixed(2)}%`,
    `Nível de risco: ${data.nivel_risco}`,
    `Endereço aproximado: ${data.endereco_aproximado}`,
    `Data e hora: ${data.data_hora}`,
    `Coordenadas: (${data.coordenadas.latitude}, ${data.coordenadas.longitude})`
  ].join('\n');
}

async function carregarDenunciasNoMapa() {
  const response = await fetch('/api/denuncias');
  const denuncias = await response.json();

  denuncias.forEach((d) => {
    const marker = L.circleMarker([d.coordenadas.latitude, d.coordenadas.longitude], {
      radius: 9,
      color: corRisco(d.nivel_risco),
      fillOpacity: 0.8
    }).addTo(map);

    marker.bindPopup(`
      <b>${d.tipo_problema}</b><br>
      Risco: ${d.nivel_risco}<br>
      Prob.: ${(d.probabilidade_ia * 100).toFixed(1)}%
    `);
  });
}

btnGeo.addEventListener('click', () => {
  if (!navigator.geolocation) {
    geoStatus.textContent = 'Geolocalização não suportada neste navegador.';
    return;
  }

  navigator.geolocation.getCurrentPosition(
    (pos) => {
      latInput.value = pos.coords.latitude;
      lonInput.value = pos.coords.longitude;
      geoStatus.textContent = `Localização capturada: ${pos.coords.latitude.toFixed(5)}, ${pos.coords.longitude.toFixed(5)}`;
      map.setView([pos.coords.latitude, pos.coords.longitude], 15);
    },
    () => {
      geoStatus.textContent = 'Falha ao capturar localização.';
    }
  );
});

form.addEventListener('submit', async (event) => {
  event.preventDefault();

  const payload = new FormData(form);
  const response = await fetch('/api/analisar', {
    method: 'POST',
    body: payload
  });

  const data = await response.json();
  if (!response.ok) {
    alert(data.erro || 'Erro ao processar imagem.');
    return;
  }

  relatorioBox.hidden = false;
  relatorioTexto.textContent = formatarRelatorio(data);

  const marker = L.circleMarker([data.coordenadas.latitude, data.coordenadas.longitude], {
    radius: 10,
    color: corRisco(data.nivel_risco),
    fillOpacity: 0.95
  }).addTo(map);

  marker.bindPopup(`<b>${data.tipo_problema}</b><br>Risco: ${data.nivel_risco}`).openPopup();
});

carregarDenunciasNoMapa();
