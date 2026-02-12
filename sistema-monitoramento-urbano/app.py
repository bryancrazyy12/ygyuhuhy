from __future__ import annotations

from datetime import datetime
from pathlib import Path
import json
import uuid

from flask import Flask, jsonify, render_template, request
from geopy.geocoders import Nominatim
from PIL import Image

from modelo.modelo_ia import classificar_problema_urbano, calcular_nivel_risco, calcular_acuracia_simulada

BASE_DIR = Path(__file__).resolve().parent
UPLOAD_DIR = BASE_DIR / "uploads"
RELATORIOS_FILE = BASE_DIR / "relatorios.json"

UPLOAD_DIR.mkdir(exist_ok=True)

app = Flask(__name__)
app.config["UPLOAD_FOLDER"] = str(UPLOAD_DIR)

geolocator = Nominatim(user_agent="sistema_monitoramento_urbano")


def carregar_relatorios() -> list[dict]:
    if not RELATORIOS_FILE.exists():
        return []
    with RELATORIOS_FILE.open("r", encoding="utf-8") as f:
        return json.load(f)


def salvar_relatorios(relatorios: list[dict]) -> None:
    with RELATORIOS_FILE.open("w", encoding="utf-8") as f:
        json.dump(relatorios, f, ensure_ascii=False, indent=2)


def obter_endereco_aproximado(latitude: float, longitude: float) -> str:
    try:
        location = geolocator.reverse((latitude, longitude), language="pt-BR", exactly_one=True)
        return location.address if location else "Endereço não encontrado"
    except Exception:
        return "Falha ao converter coordenadas em endereço"


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")


@app.route("/api/denuncias", methods=["GET"])
def listar_denuncias():
    return jsonify(carregar_relatorios())


@app.route("/api/estatisticas", methods=["GET"])
def estatisticas():
    relatorios = carregar_relatorios()
    por_categoria: dict[str, int] = {}
    por_risco: dict[str, int] = {}

    for relatorio in relatorios:
        categoria = relatorio["tipo_problema"]
        risco = relatorio["nivel_risco"]
        por_categoria[categoria] = por_categoria.get(categoria, 0) + 1
        por_risco[risco] = por_risco.get(risco, 0) + 1

    return jsonify(
        {
            "total_denuncias": len(relatorios),
            "por_categoria": por_categoria,
            "por_risco": por_risco,
            "acuracia_simulada": calcular_acuracia_simulada(len(relatorios)),
        }
    )


@app.route("/api/analisar", methods=["POST"])
def analisar_imagem():
    if "imagem" not in request.files:
        return jsonify({"erro": "Imagem não enviada"}), 400

    imagem_file = request.files["imagem"]
    latitude = request.form.get("latitude", type=float)
    longitude = request.form.get("longitude", type=float)

    if latitude is None or longitude is None:
        return jsonify({"erro": "Geolocalização inválida"}), 400

    image_id = f"{uuid.uuid4().hex}.jpg"
    image_path = UPLOAD_DIR / image_id
    imagem_file.save(image_path)

    image = Image.open(image_path).convert("RGB")
    tipo_problema, probabilidade, detalhes_modelo = classificar_problema_urbano(image)
    nivel_risco = calcular_nivel_risco(tipo_problema, probabilidade)
    endereco = obter_endereco_aproximado(latitude, longitude)

    relatorio = {
        "id": uuid.uuid4().hex,
        "tipo_problema": tipo_problema,
        "probabilidade_ia": round(float(probabilidade), 4),
        "nivel_risco": nivel_risco,
        "endereco_aproximado": endereco,
        "data_hora": datetime.now().isoformat(timespec="seconds"),
        "coordenadas": {"latitude": latitude, "longitude": longitude},
        "detalhes_modelo": detalhes_modelo,
        "imagem_arquivo": image_id,
    }

    relatorios = carregar_relatorios()
    relatorios.append(relatorio)
    salvar_relatorios(relatorios)

    return jsonify(relatorio)


if __name__ == "__main__":
    app.run(debug=True)
