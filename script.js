async function carregarStatus() {
    try {
        const response = await fetch('http://127.0.0.1:5000/api/status-sefaz');
        const dados = await response.json();
        const container = document.getElementById('status-container');

        // Limpa o container antes de renderizar
        container.innerHTML = "";

        if (dados.status_geral === "OK") {
            container.innerHTML = `
                <div style="background: #e6fffa; border: 1px solid #38b2ac; padding: 15px; border-radius: 8px;">
                    <h3 style="margin: 0; color: #2c7a7b;">Monitor Sefaz</h3>
                    <p style="color: #285e61; margin-top: 10px;">✔️ ${dados.mensagem}</p>
                </div>`;
        } else {
            let listaDetalhes = "";
            if (dados.detalhes) {
                listaDetalhes = `<ul style="margin-top: 10px; color: #742a2a;">` + 
                                dados.detalhes.map(d => `<li>${d}</li>`).join('') + 
                                `</ul>`;
            }

            container.innerHTML = `
                <div style="background: #fff5f5; border: 1px solid #feb2b2; padding: 15px; border-radius: 8px;">
                    <h3 style="margin: 0; color: #9b2c2c;">Monitor Sefaz</h3>
                    <p style="color: #c53030; margin-top: 10px; font-weight: bold;">⚠️ ${dados.mensagem}</p>
                    ${listaDetalhes}
                </div>`;
        }
    } catch (e) {
        document.getElementById('status-container').innerHTML = "Erro ao conectar ao servidor.";
    }
}
carregarStatus();