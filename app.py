from flask import Flask, jsonify
from flask_cors import CORS
import requests
from bs4 import BeautifulSoup

app = Flask(__name__)
CORS(app)

def obter_dados_sefaz():
    url = "https://www.nfe.fazenda.gov.br/portal/disponibilidade.aspx"
    status_map = {
        "bola_verde_P": "OK",
        "bola_amarela_P": "Instável",
        "bola_vermelha_P": "Indisponível"
    }E
    headers = {"User-Agent": "Mozilla/5.0"}

    try:
        res = requests.get(url, headers=headers, timeout=10)
        soup = BeautifulSoup(res.text, "html.parser")
        tabela = soup.find("table", class_="tabelaListagemDados")
        
        if not tabela:
            return None

        colunas = [th.get_text(strip=True) for th in tabela.find_all("tr")[0].find_all("th")]
        servicos_nomes = colunas[1:]

        for row in tabela.find_all("tr")[1:]:
            cols = row.find_all("td")
            if "SVRS" in cols[0].get_text(strip=True).upper():
                status_extraido = {}
                for i, col in enumerate(cols[1:]):
                    img = col.find("img")
                    if img:
                        img_nome = img['src'].split("/")[-1].replace(".png", "")
                        valor = status_map.get(img_nome, "Desconhecido")
                    else:
                        valor = col.get_text(strip=True) or "-"
                    status_extraido[servicos_nomes[i]] = valor
                return status_extraido
    except Exception as e:
        print(f"Erro no Scraper: {e}")
    return None

@app.route('/api/status-sefaz', methods=['GET'])
def api_status():
    dados = obter_dados_sefaz()
    
    if not dados:
        return jsonify({"status_geral": "ERRO", "mensagem": "Portal SEFAZ inacessível"}), 500

    falhas = []
    for servico, status in dados.items():
        if servico not in ["Autorizador", "Tempo Médio"]:
            if status != "OK":
                falhas.append(f"{servico}: {status}")

    if not falhas:
        return jsonify({
            "status_geral": "OK",
            "mensagem": "SVRS: Todos os serviços operando normalmente."
        })
    else:
        return jsonify({
            "status_geral": "ERRO",
            "mensagem": "SVRS: Foram detectadas instabilidades.",
            "detalhes": falhas
        })

if __name__ == '__main__':
    app.run(debug=True, port=5000)