"""Regressão HTTP do cadastro de pets, com dados isolados em memória."""

from pathlib import Path
import sys
import types
import unittest

from jinja2 import DictLoader


def carregar_aplicacao():
    pasta = Path(__file__).resolve().parents[1] / "Sistema_de_Gerenciamento_Pets"
    caminho = pasta / "main.py"
    modulo = types.ModuleType("pets_regression_app")
    modulo.__file__ = str(caminho)
    sys.modules[modulo.__name__] = modulo
    try:
        exec(compile(caminho.read_text(encoding="utf-8"), str(caminho), "exec"),
             modulo.__dict__)
    finally:
        sys.modules.pop(modulo.__name__, None)
    modulo.app.config.update(TESTING=True, SECRET_KEY="synthetic-test-key")
    modulo.app.jinja_loader = DictLoader({
        nome: (pasta / "templates" / nome).read_text(encoding="utf-8")
        for nome in ("register.html", "pets.html")
    })
    return modulo


class CadastroPetsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.modulo = carregar_aplicacao()

    def setUp(self):
        self.modulo.PETS.clear()
        self.client = self.modulo.app.test_client()
        with self.client.session_transaction() as sessao:
            sessao["usuario"] = "usuario-sintetico"

    def test_formulario_inicial_abre_sem_erro(self):
        resposta = self.client.get("/register")
        self.assertEqual(resposta.status_code, 200)
        self.assertIn('<form method="POST">', resposta.get_data(as_text=True))
        self.assertNotIn('role="alert"', resposta.get_data(as_text=True))
        self.assertEqual(self.modulo.PETS, [])

    def test_nome_ausente_vazio_ou_em_branco_nao_cadastra_pet(self):
        for nome in (None, "", "  \t\n  "):
            with self.subTest(nome=nome):
                existente = {"nome": "Pet sintético existente"}
                self.modulo.PETS[:] = [existente.copy()]
                dados = {} if nome is None else {"nome": nome}
                resposta = self.client.post("/register", data=dados)
                self.assertEqual(resposta.status_code, 400)
                self.assertIn("Informe o nome do pet.", resposta.get_data(as_text=True))
                self.assertIn('role="alert"', resposta.get_data(as_text=True))
                self.assertEqual(self.modulo.PETS, [existente])

    def test_erro_preserva_campos_preenchidos_e_escapa_html(self):
        resposta = self.client.post("/register", data={
            "nome": " ", "especie": "<script>alert(1)</script>",
            "idade": "3", "sexo": "F", "cor": "Preto",
            "proprietario": 'Pessoa "sintética"', "cpf": "00000000000",
            "endereco": "Rua sintética & exemplo",
        })
        self.assertEqual(resposta.status_code, 400)
        html = resposta.get_data(as_text=True)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", html)
        self.assertNotIn("<script>", html)
        self.assertIn("Pessoa &#34;sintética&#34;", html)
        self.assertIn("Rua sintética &amp; exemplo", html)
        for valor in ("3", "F", "Preto", "00000000000"):
            self.assertIn('value="' + valor + '"', html)
        self.assertEqual(self.modulo.PETS, [])

    def test_nome_valido_com_campos_opcionais_vazios_continua_aceito(self):
        resposta = self.client.post("/register", data={"nome": "  Pet sintético  "})
        self.assertEqual(resposta.status_code, 302)
        self.assertTrue(resposta.headers["Location"].endswith("/pets"))
        self.assertEqual(len(self.modulo.PETS), 1)
        self.assertEqual(self.modulo.PETS[0]["nome"], "Pet sintético")
        self.assertTrue(all(valor == "" for chave, valor in self.modulo.PETS[0].items()
                            if chave != "nome"))
        lista = self.client.get("/pets")
        self.assertEqual(lista.status_code, 200)
        self.assertIn("Pet sintético", lista.get_data(as_text=True))

    def test_cadastro_completo_preserva_limpeza_dos_campos(self):
        dados = {"nome": " Pet sintético ", "especie": " Canino ", "idade": " 0 ",
                 "sexo": " M ", "cor": " Branco ", "proprietario": " Pessoa sintética ",
                 "cpf": " 00000000000 ", "endereco": " Endereço sintético "}
        resposta = self.client.post("/register", data=dados)
        self.assertEqual(resposta.status_code, 302)
        self.assertEqual(self.modulo.PETS, [{chave: valor.strip()
                                          for chave, valor in dados.items()}])

    def test_corrigir_nome_apos_erro_cria_somente_um_registro(self):
        self.assertEqual(self.client.post("/register", data={"nome": " "}).status_code, 400)
        self.assertEqual(self.client.post("/register", data={"nome": "Corrigido"}).status_code, 302)
        self.assertEqual(len(self.modulo.PETS), 1)
        self.assertEqual(self.modulo.PETS[0]["nome"], "Corrigido")

    def test_visitante_sem_sessao_nao_acessa_nem_cadastra(self):
        with self.client.session_transaction() as sessao:
            sessao.clear()
        for metodo in ("get", "post"):
            with self.subTest(metodo=metodo):
                resposta = getattr(self.client, metodo)("/register")
                self.assertEqual(resposta.status_code, 302)
                self.assertTrue(resposta.headers["Location"].endswith("/login"))
        self.assertEqual(self.modulo.PETS, [])


if __name__ == "__main__":
    unittest.main()
