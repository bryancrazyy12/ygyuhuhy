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

function formatarRelatorio(data) {
  return data.relatorio_descritivo || [
    `Tipo de problema: ${data.tipo_problema}`,
    `Endereço aproximado: ${data.endereco_aproximado}`,
    `Data e hora: ${data.data_hora}`,
    `Coordenadas: (${data.coordenadas.latitude.toFixed(10)}, ${data.coordenadas.longitude.toFixed(10)})`
  ].join('\n');
}

async function carregarDenunciasNoMapa() {
  const response = await fetch('/api/denuncias');
  const denuncias = await response.json();

  denuncias.forEach((d) => {
    const antifraude = d.analise_antifraude || {};
    const pontuacao = antifraude.pontuacao || '?';
    
    const marker = L.circleMarker([d.coordenadas.latitude, d.coordenadas.longitude], {
      radius: 9,
      color: pontuacao >= 80 ? 'green' : pontuacao >= 50 ? 'orange' : 'red',
      fillOpacity: 0.8
    }).addTo(map);

    marker.bindPopup(`
      <b>${d.tipo_problema}</b><br>
      Confiabilidade: ${pontuacao}/100<br>
      Local: ${d.endereco_aproximado}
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
    // Tratamento de erro de antifraude
    let mensagemErro = data.erro || 'Erro ao processar imagem.';
    if (data.pontuacao_confiabilidade !== undefined) {
      mensagemErro += `\n\nPontuação de Confiabilidade: ${data.pontuacao_confiabilidade}/100`;
      mensagemErro += '\n\nDetalhes:\n';
      for (const [chave, valor] of Object.entries(data.detalhes_antifraude || {})) {
        mensagemErro += `• ${chave}: ${valor}\n`;
      }
    }
    alert(mensagemErro);
    return;
  }

  relatorioBox.hidden = false;
  relatorioTexto.textContent = formatarRelatorio(data);

  const antifraude = data.analise_antifraude || {};
  const pontuacao = antifraude.pontuacao || 50;
  const corMarcador = pontuacao >= 80 ? 'green' : pontuacao >= 50 ? 'orange' : 'red';

  const marker = L.circleMarker([data.coordenadas.latitude, data.coordenadas.longitude], {
    radius: 10,
    color: corMarcador,
    fillOpacity: 0.95
  }).addTo(map);

  marker.bindPopup(`<b>${data.tipo_problema}</b><br>Confiabilidade: ${pontuacao}/100`).openPopup();
});

carregarDenunciasNoMapa();
