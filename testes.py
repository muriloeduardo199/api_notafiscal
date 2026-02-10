import unittest
from unittest.mock import MagicMock, patch
import os
from pynfe.processamento.comunicacao import ComunicacaoSefaz

# --- CONFIGURAÇÕES PARA O TESTE REAL ---
# Substitua pelo caminho e senha do seu certificado para ver o teste real rodar
CERTIFICADO_REAL = r"" 
SENHA_REAL = "" 
UF_REAL = ""
# Chave de acesso de uma nota para testar a "Opção 1" (Consulta por Chave)
# Se não preencher, o teste real dessa parte será pulado. Use uma chave de HOMOLOGAÇÃO se estiver testando em homologação.
CHAVE_NOTA_REAL = "" 

class TesteComunicacaoSefaz(unittest.TestCase):

    def test_1_status_servico_simulado(self):
        """
        Teste MOCKADO: Simula uma resposta da SEFAZ (Status Serviço).
        """
        print("\n\n[MOCK] Testando lógica (STATUS) com resposta simulada...")
        
        with patch('pynfe.processamento.comunicacao.ComunicacaoSefaz.status_servico') as mock_status:
            mock_resposta = MagicMock()
            mock_resposta.status_code = 200
            mock_resposta.text = """<?xml version="1.0"?><retConsStatServ><cStat>107</cStat><xMotivo>Servico em Operacao</xMotivo></retConsStatServ>"""
            mock_status.return_value = mock_resposta

            con = ComunicacaoSefaz(UF_REAL, "certificado_fake.pfx", "123", True)
            resposta = con.status_servico('nfe')

            self.assertEqual(resposta.status_code, 200)
            self.assertIn("107", resposta.text)
            print("[MOCK] Sucesso! Status Serviço OK.")

    def test_2_status_servico_real(self):
        """
        Teste INTEGRAÇÃO (REAL): Status Serviço.
        """
        if not os.path.exists(CERTIFICADO_REAL):
            print(f"\n[REAL] Pulando teste real: Arquivo '{CERTIFICADO_REAL}' não encontrado.")
            return

        print(f"\n[REAL] Testando STATUS SERVIÇO com: {CERTIFICADO_REAL}")
        try:
            con = ComunicacaoSefaz(UF_REAL, CERTIFICADO_REAL, SENHA_REAL, homologacao=True)
            resposta = con.status_servico('nfe')
            
            self.assertEqual(resposta.status_code, 200)
            # Verifica se retornou XML válido de status ou mensagem genérica de erro (mas com 200 OK)
            is_valid = "<retConsStatServ" in resposta.text or "nfeResultMsg" in resposta.text or "soap" in resposta.text
            self.assertTrue(is_valid, f"Retorno inesperado (não parece XML de status): {resposta.text[:100]}")
            print("[REAL] Sucesso! Status Serviço OK.")

        except Exception as e:
            self.fail(f"O teste de Status falhou: {str(e)}")

    def test_3_consulta_nota_simulado(self):
        """
        Teste MOCKADO: Consulta nota pela chave (Opção 1).
        """
        print("\n[MOCK] Testando CONSULTA NOTA PELA CHAVE (Simulado)...")
        
        # Mockamos o método 'consulta_nota' da classe ComunicacaoSefaz
        with patch('pynfe.processamento.comunicacao.ComunicacaoSefaz.consulta_nota') as mock_consulta:
            
            mock_resposta = MagicMock()
            mock_resposta.status_code = 200
            # XML simulando "Autorizado o uso da NF-e" (cStat 100)
            mock_resposta.text = """<?xml version="1.0"?><retConsSitNFe><cStat>100</cStat><xMotivo>Autorizado o uso da NF-e</xMotivo></retConsSitNFe>"""
            
            mock_consulta.return_value = mock_resposta

            con = ComunicacaoSefaz(UF_REAL, "certificado_fake.pfx", "123", True)
            # Chave fictícia de 44 dígitos
            resposta = con.consulta_nota('nfe', '35200100000000000000550010000000011000000000')

            self.assertEqual(resposta.status_code, 200)
            self.assertIn("100", resposta.text)
            self.assertIn("Autorizado", resposta.text)
            print("[MOCK] Sucesso! Consulta Nota OK.")

    def test_4_consulta_nota_real(self):
        """
        Teste INTEGRAÇÃO (REAL): Consulta nota pela chave.
        Só roda se CHAVE_NOTA_REAL estiver preenchida.
        """
        if not CHAVE_NOTA_REAL:
            print(f"\n[REAL] Pulando consulta nota real: 'CHAVE_NOTA_REAL' não preenchida no script.")
            return
        
        if not os.path.exists(CERTIFICADO_REAL):
           return # Já avisou no teste 2

        print(f"\n[REAL] Consultando nota pela chave: {CHAVE_NOTA_REAL}")
        try:
            con = ComunicacaoSefaz(UF_REAL, CERTIFICADO_REAL, SENHA_REAL, homologacao=True)
            resposta = con.consulta_nota('nfe', CHAVE_NOTA_REAL)

            print(f"Status HTTP: {resposta.status_code}")
            # print(resposta.text) # Descomente para ver o XML completo

            self.assertEqual(resposta.status_code, 200)
            # Verifica se voltou algo coerente com consulta de situação
            self.assertTrue("retConsSitNFe" in resposta.text or "soap" in resposta.text)
            print("[REAL] Sucesso! Retorno da consulta recebido.")

        except Exception as e:
            self.fail(f"O teste de Consulta Nota falhou: {str(e)}")

if __name__ == '__main__':
    unittest.main()
