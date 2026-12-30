from flask import Flask, request, Response
import json, os, unicodedata
from datetime import date

app = Flask(__name__)
FICHEIRO = "orcamentos.json"

def carregar():
    if os.path.exists(FICHEIRO):
        with open(FICHEIRO) as f:
            return json.load(f)
    return []

def guardar(dados):
    with open(FICHEIRO, "w") as f:
        json.dump(dados, f, indent=2, ensure_ascii=False)

def fazer_pdf(o):
    linhas = [
        "FRED DIGITAL TOOLS",
        "Orcamento: " + o["numero"],
        "Data: " + o["data"],
        "",
        "Cliente: " + o["cliente"],
        "Servico: " + o["servico"],
        f"Preco: {o['preco']:.2f} MT",
        f"Quantidade: {o['quantidade']}",
        "",
        f"TOTAL: {o['total']:.2f} MT",
        "",
        "Obrigado pela preferencia!"
    ]
    texto = ""
    y = 800
    for l in linhas:
        l = unicodedata.normalize("NFKD", l).encode("ascii", "ignore").decode()
        l = l.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
        texto += f"BT /F1 16 Tf 50 {y} Td ({l}) Tj ET\n"
        y -= 28
    objetos = []
    objetos.append("<< /Type /Catalog /Pages 2 0 R >>")
    objetos.append("<< /Type /Pages /Kids [3 0 R] /Count 1 >>")
    objetos.append("<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>")
    objetos.append(f"<< /Length {len(texto)} >>\nstream\n{texto}endstream")
    objetos.append("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>")
    pdf = "%PDF-1.4\n"
    pos = []
    for i, obj in enumerate(objetos, 1):
        pos.append(len(pdf.encode()))
        pdf += f"{i} 0 obj\n{obj}\nendobj\n"
    inicio = len(pdf.encode())
    pdf += f"xref\n0 {len(objetos)+1}\n0000000000 65535 f \n"
    for p in pos:
        pdf += f"{p:010d} 00000 n \n"
    pdf += f"trailer\n<< /Size {len(objetos)+1} /Root 1 0 R >>\nstartxref\n{inicio}\n%%EOF"
    return pdf.encode()

@app.route("/", methods=["GET", "POST"])
def home():
    resultado = ""
    if request.method == "POST":
        cliente = request.form["cliente"]
        servico = request.form["servico"]
        preco = float(request.form["preco"])
        quantidade = int(request.form["quantidade"])
        total = preco * quantidade
        dados = carregar()
        numero = f"ORC-{len(dados)+1:03d}"
        orc = {"numero": numero, "data": str(date.today()), "cliente": cliente, "servico": servico, "preco": preco, "quantidade": quantidade, "total": total}
        dados.append(orc)
        guardar(dados)
        resultado = f"""
        <div class="resultado">
        <h3>Orcamento criado</h3>
        Numero: {numero}<br>
        Data: {orc['data']}<br>
        Cliente: {cliente}<br>
        Servico: {servico}<br>
        <b>Total: {total:.2f} MT</b><br><br>
        <a href="/pdf/{numero}"><button>Baixar PDF</button></a>
        </div>
        """
    return f"""
    <!DOCTYPE html>
    <html lang="pt"><head>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Fred Digital Tools</title>
    <style>
    body{{font-family:Arial;background:#101827;color:white;text-align:center;padding:20px}}
    .caixa{{background:#1f2a3d;padding:25px;border-radius:18px;max-width:420px;margin:auto}}
    input{{width:90%;padding:14px;margin:8px;border-radius:10px;border:0}}
    button{{background:#2563eb;color:white;padding:14px 25px;border:0;border-radius:10px;font-size:16px}}
    .resultado{{background:#14532d;padding:18px;border-radius:14px;margin-top:20px}}
    </style></head><body>
    <div class="caixa">
    <h1>Fred Digital Tools</h1>
    <p>Criar Orcamento</p>
    <form method="POST">
    <input name="cliente" placeholder="Nome do cliente" required>
    <input name="servico" placeholder="Servico" required>
    <input name="preco" type="number" step="0.01" placeholder="Preco em MT" required>
    <input name="quantidade" type="number" placeholder="Quantidade" required>
    <br><button>Criar Orcamento</button>
    </form>
    {resultado}
    </div></body></html>
    """

@app.route("/pdf/<numero>")
def pdf(numero):
    for o in carregar():
        if o["numero"] == numero:
            return Response(fazer_pdf(o), mimetype="application/pdf", headers={"Content-Disposition": f"attachment; filename={numero}.pdf"})
    return "Nao encontrado", 404

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
