from pynfe.processamento.comunicacao import ComunicacaoSefaz
from pynfe.processamento.serializacao import SerializacaoXML
from pynfe.entidades.nfe import Nfe
from pynfe.entidades.emitente import Emitente, Endereco as EnderecoEmitente
from pynfe.entidades.destinatario import Destinatario, Endereco as EnderecoDestinatario
from pynfe.entidades.produto import Produto, Detalhe, Imposto
from pynfe.entidades.impostos import ICMS, PIS, COFINS
from pynfe.entidades.notafiscal import Identificacao, Ide, Transporte, Pagamento, DetalhePagamento
from pynfe.utils.flags import CODIGO_REGIME_TRIBUTARIO, MODELO_DOCUMENTO

# ==============================================================================
# CONFIGURAÇÕES GERAIS
# ==============================================================================
# IMPORTANTE: Em produção, esses dados viriam do seu banco de dados ou API
UF = 'SP'
CERTIFICADO = ''
SENHA = 'senha'

# ==============================================================================
# 1. EMITENTE (Quem está vendendo)
# ==============================================================================
emitente = Emitente(
    CNPJ='00000000000191',
    xNome='EMPRESA DE TESTE LTDA',
    xFant='MINHA LOJA',
    IE='123456789', # Inscrição Estadual
    CRT=CODIGO_REGIME_TRIBUTARIO['SIMPLES_NACIONAL'], # 1=Simples, 3=Normal
    enderEmit=EnderecoEmitente(
        xLgr='Rua Exemplo',
        nro='100',
        xBairro='Centro',
        cMun='3550308',  # Código IBGE do Município (ex: São Paulo)
        xMun='Sao Paulo',
        UF='SP',
        CEP='01001000',
        cPais='1058',    # Brasil
        xPais='BRASIL',
        fone='1199999999'
    )
)

# ==============================================================================
# 2. DESTINATÁRIO (Quem está comprando)
# ==============================================================================
destinatario = Destinatario(
    CPF='11111111111', # Ou CNPJ
    xNome='CLIENTE CONSUMIDOR FINAL',
    indIEDest='9',     # 9 = Não Contribuinte (Pessoa Física), 1 = Contribuinte
    enderDest=EnderecoDestinatario(
        xLgr='Av Paulista',
        nro='1500',
        xBairro='Bela Vista',
        cMun='3550308',
        xMun='Sao Paulo',
        UF='SP',
        CEP='01311200',
        cPais='1058',
        xPais='BRASIL',
        fone='1188888888'
    )
)

# ==============================================================================
# 3. PRODUTOS E IMPOSTOS (O item mais complexo)
# ==============================================================================
# Exemplo: Venda de uma Caneta
prod1 = Produto(
    cProd='COD001',             # Código do produto no seu sistema
    cEAN='SEM GTIN',            # Código de barras (GTIN)
    xProd='CANETA AZUL ESFEROGRAFICA',
    NCM='96081000',             # Classificação Fiscal
    CFOP='5102',                # Código Fiscal de Operações (Venda Mercadoria)
    uCom='UN',                  # Unidade Comercial
    qCom='10.0000',             # Quantidade Comercial
    vUnCom='1.5000',            # Valor Unitário
    vProd='15.00',              # Valor Total do Produto (10 * 1.50)
    cEANTrib='SEM GTIN',
    uTrib='UN',
    qTrib='10.0000',
    vUnTrib='1.5000',
    indTot='1'                  # Indica se compõe o valor total da nota
)

# Impostos do Produto (Exemplo para Simples Nacional - CSOSN 102)
# ATENÇÃO: Contadores devem fornecer essas regras!
icms = ICMS(
    orig='0',    # 0 = Nacional
    CSOSN='102', # Tributada pelo Simples Nacional sem permissão de crédito
    modBC='3'
)
pis = PIS(CST='07')    # 07 = Operação Isenta de Contribuição
cofins = COFINS(CST='07')

# Junta Produto + Impostos em um Detalhe
detalhe1 = Detalhe(
    produto=prod1,
    imposto=Imposto(ICMS=icms, PIS=pis, COFINS=cofins)
)

# ==============================================================================
# 4. PAGAMENTO (Como será pago)
# ==============================================================================
pagamento = Pagamento(
    detalhe_pagamento=[
        DetalhePagamento(
            tPag='01',    # 01=Dinheiro, 03=Cartão Crédito, etc.
            vPag='15.00'  # Valor total
        )
    ]
)

# ==============================================================================
# 5. DADOS DA NOTA E TRANSPORTE
# ==============================================================================
identificacao = Identificacao(
    cUF='35',                # Código IBGE do Estado (SP=35)
    natOp='VENDA DE MERCADORIA',
    mod=MODELO_DOCUMENTO['NFE'], # 55=NFe, 65=NFCe
    serie='1',
    nNF='1050',              # Número da Nota (Sequencial, não pode repetir)
    dhEmi='2026-02-10T12:00:00-03:00',
    tpNF='1',                # 1=Saída, 0=Entrada
    idDest='1',              # 1=Operação interna (dentro do estado)
    tpImp='1',               # 1=Retrato, 2=Paisagem
    tpEmis='1',              # 1=Normal
    finNFe='1',              # 1=Normal, 4=Devolução
    indFinal='1',            # 1=Consumidor Final
    indPres='1',             # 1=Presencial
    procEmi='0',             # 0=Aplicativo do Contribuinte
)

# Transporte (Frete)
transporte = Transporte(modFrete='9') # 9=Sem Frete

# ==============================================================================
# 6. MONTAGEM FINAL DA NFE
# ==============================================================================
nfe = Nfe(
    ide=identificacao,
    emit=emitente,
    dest=destinatario,
    detalhes=[detalhe1], # Lista de produtos
    transp=transporte,
    pag=pagamento
)

# ==============================================================================
# 7. SERIALIZAÇÃO, ASSINATURA E ENVIO
# ==============================================================================
def emitir_nota_exemplo():
    # 1. Transformar Objeto Python em XML Assinado
    serializador = SerializacaoXML(nfe, homologacao=True)
    nfe_xml = serializador.renderizar()
    
    # 2. Assinar (A biblioteca faz isso magicamente se configurar certo)
    # Na PyNFe, a assinatura acontece ou no renderizar (se passar cert) ou no envio.
    # Vamos configurar a comunicação direto:
    
    con = ComunicacaoSefaz(
        uf=UF,
        certificado=CERTIFICADO,
        senha=SENHA,
        homologacao=True
    )

    # 3. Assinar o XML antes de enviar (Importante!)
    # A classe SerializacaoXML já gera o XML bruto, mas a assinatura é feita aqui:
    xml_assinado = con.assinatura(nfe_xml, algoritmo='sha1')

    # 4. Enviar para Autorização (Sincrono = 1 para receber resposta na hora)
    print("Enviando nota para a SEFAZ...")
    
    # OBS: precisa de um ID de Lote único (aqui usei 1 fixo)
    code, resposta_xml, nota = con.autorizacao(
        modelo='55',
        nota_fiscal=xml_assinado,
        id_lote=123, 
        ind_sinc=1
    )

    print(f"Código Retorno: {code}")
    # Se code == 0, SUCESSO! 
    # resposta_xml terá o protocolo de autorização e o XML final da nota (ProcNFe)
    print("XML Retorno:", resposta_xml.text if hasattr(resposta_xml, 'text') else resposta_xml)

if __name__ == '__main__':
    # emitir_nota_exemplo() # Cuidado ao descomentar!
    print("Arquivo de exemplo gerado. Configure os dados reais antes de executar.")
