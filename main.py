from fastapi import FastAPI, HTTPException, Form, UploadFile, File
from pynfe.processamento.comunicacao import ComunicacaoSefaz
import os
import shutil
import tempfile

app = FastAPI(
    title="API NFe - TadaSoftware",
    description="API para comunicação com a SEFAZ utilizando a biblioteca PyNFe.",
    version="1.0.0"
)

@app.get("/")
def read_root():
    return {"message": "API de Nota Fiscal Eletrônica rodando. Acesse /docs para documentação."}

@app.post("/sefaz/status")
def consultar_status_sefaz(
    certificado_arquivo: UploadFile = File(..., description="Arquivo do certificado digital (.pfx)"),
    certificado_senha: str = Form(..., title="Senha", description="Senha do certificado digital."),
    uf: str = Form(..., min_length=2, max_length=2, title="UF", description="Sigla da Unidade Federativa (ex: SP, RJ, MG)."),
    homologacao: bool = Form(True, title="Homologação", description="True para ambiente de testes, False para Produção."),
    simular: bool = Form(False, title="Simular Resposta", description="Se True, retorna uma resposta simulada (Mock) sem conectar na SEFAZ.")
):
    """
    Consulta o Status do Serviço da SEFAZ.
    Suporta modo Real (conecta na SEFAZ) ou Simulado (retorna mock).
    """
    try:
        # Salva o arquivo temporariamente
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pfx") as tmp_certificado:
            shutil.copyfileobj(certificado_arquivo.file, tmp_certificado)
            tempo_certificado_path = tmp_certificado.name

        try:
            con = ComunicacaoSefaz(
                uf=uf,
                certificado=tempo_certificado_path,
                certificado_senha=certificado_senha,
                homologacao=homologacao
            )
            
            if simular:
                # Retorno Simulado (Mock) - "Status Serviço"
                return {
                    "modo": "SIMULADO",
                    "status_code": 200,
                    "xml_retorno": """<?xml version="1.0"?><retConsStatServ><cStat>107</cStat><xMotivo>Servico em Operacao (MOCK)</xMotivo></retConsStatServ>"""
                }
            else:
                # Realiza a consulta real
                retorno = con.status_servico('nfe') 
                return {
                    "modo": "REAL",
                    "status_code": retorno.status_code,
                    "xml_retorno": retorno.text
                }

        finally:
            if os.path.exists(tempo_certificado_path):
                os.unlink(tempo_certificado_path)

    except Exception as e:
        print(f"Erro na comunicação SEFAZ (Status): {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/sefaz/consulta-nota")
def consultar_nota_sefaz(
    certificado_arquivo: UploadFile = File(..., description="Arquivo do certificado digital (.pfx)"),
    certificado_senha: str = Form(..., title="Senha", description="Senha do certificado digital."),
    uf: str = Form(..., min_length=2, max_length=2, title="UF", description="Sigla da Unidade Federativa (ex: SP, RJ, MG)."),
    chave: str = Form(..., min_length=44, max_length=44, title="Chave de Acesso", description="Chave de acesso da NFe (44 dígitos)."),
    homologacao: bool = Form(True, title="Homologação", description="True para ambiente de testes, False para Produção."),
    simular: bool = Form(False, title="Simular Resposta", description="Se True, retorna uma resposta simulada (Mock) sem conectar na SEFAZ.")
):
    """
    Consulta uma Nota Fiscal pela Chave de Acesso.
    Suporta modo Real (conecta na SEFAZ) ou Simulado (retorna mock).
    """
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pfx") as tmp_certificado:
            shutil.copyfileobj(certificado_arquivo.file, tmp_certificado)
            tempo_certificado_path = tmp_certificado.name

        try:
            con = ComunicacaoSefaz(
                uf=uf,
                certificado=tempo_certificado_path,
                certificado_senha=certificado_senha,
                homologacao=homologacao
            )
            
            if simular:
                # Retorno Simulado (Mock) - "Consulta Nota"
                return {
                    "modo": "SIMULADO",
                    "status_code": 200,
                    "xml_retorno": """<?xml version="1.0"?><retConsSitNFe><cStat>100</cStat><xMotivo>Autorizado o uso da NF-e (MOCK)</xMotivo></retConsSitNFe>"""
                }
            else:
                # Realiza a consulta real
                retorno = con.consulta_nota('nfe', chave) 
                return {
                    "modo": "REAL",
                    "status_code": retorno.status_code,
                    "xml_retorno": retorno.text
                }

        finally:
            if os.path.exists(tempo_certificado_path):
                os.unlink(tempo_certificado_path)

    except Exception as e:
        print(f"Erro na comunicação SEFAZ (Consulta Nota): {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
