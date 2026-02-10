from pynfe.processamento.comunicacao import ComunicacaoSefaz
import os

# Configurações Iniciais
# IMPORTANTE: Você precisa ter um arquivo de certificado digital (.pfx) válido.
# Coloque o caminho o caminho absoluto ou relativo para o seu arquivo .pfx abaixo.
caminho_certificado = "caminho/para/seu/certificado.pfx" 
senha_certificado = "sua_senha_aqui"
uf = "SP" # Sigla do Estado (ex: SP, RJ, PR, MG)
homologacao = True # True para testes (Homologação), False para produção

def consultar_status_sefaz():
    if not os.path.exists(caminho_certificado):
        print(f"ERRO: Arquivo de certificado não encontrado em: {caminho_certificado}")
        print("Por favor, edite o arquivo 'consulta_status.py' e configure o caminho correto do certificado.")
        return

    try:
        # Inicializa a comunicação com a SEFAZ
        con = ComunicacaoSefaz(
            uf=uf,
            certificado=caminho_certificado,
            senha=senha_certificado,
            homologacao=homologacao
        )

        print(f"Consultando status do serviço ({'Homologação' if homologacao else 'Produção'}) para UF: {uf}...")
        
        # Realiza a consulta de status (tipo 'nfe' ou 'nfce')
        retorno = con.status_servico('nfe')
        
        # O retorno contém o XML da resposta
        print("\nRetorno da SEFAZ:")
        print(retorno.text)

    except Exception as e:
        print(f"\nOcorreu um erro durante a consulta: {e}")

if __name__ == "__main__":
    consultar_status_sefaz()
