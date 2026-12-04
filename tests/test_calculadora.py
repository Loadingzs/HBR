import importlib.util
from html.parser import HTMLParser
from pathlib import Path
import unittest

from fastapi.testclient import TestClient


class Formulario(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.campos = {}
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "input" and "name" in attrs:
            self.campos[attrs["name"]] = attrs


class CalculadoraTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        arquivo = Path(__file__).resolve().parents[1] / "aula25" / "main.py"
        spec = importlib.util.spec_from_file_location("calculadora_em_teste", arquivo)
        modulo = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(modulo)
        cls.client = TestClient(modulo.app_web)

    def calcular(self, **campos):
        return self.client.post("/calcular", data=campos)

    def test_pagina_inicial_renderiza_formulario_sem_codigo_python(self):
        resposta = self.client.get("/")
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(Formulario(resposta.text).campos["resultado"]["value"], "0")
        self.assertNotIn("from fastapi", resposta.text)
        self.assertNotIn("main.py", resposta.text)

    def test_quatro_operacoes_com_decimais_e_negativos(self):
        for operador, esperado in [("+", 5.5), ("-", -1.5), ("*", 7), ("/", 2 / 3.5)]:
            with self.subTest(operador=operador):
                resposta = self.calcular(valor1="2", operador=operador, valor2="3.5")
                self.assertEqual(resposta.status_code, 200)
                self.assertAlmostEqual(float(Formulario(resposta.text).campos["resultado"]["value"]), esperado)
        resposta = self.calcular(valor1="-6", operador="/", valor2="2")
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(float(Formulario(resposta.text).campos["resultado"]["value"]), -3)

    def test_divisao_por_zero_mostra_erro_sem_resultado(self):
        for zero in ["0", "-0.0"]:
            with self.subTest(zero=zero):
                resposta = self.calcular(valor1="10", operador="/", valor2=zero)
                self.assertEqual(resposta.status_code, 400)
                self.assertIn("Não é possível dividir por zero.", resposta.text)
                self.assertEqual(Formulario(resposta.text).campos["resultado"]["value"], "")

    def test_campos_ausentes_vazios_ou_nao_numericos(self):
        for campos in [{}, {"valor1": "", "operador": "+", "valor2": "1"},
                       {"valor1": "abc", "operador": "+", "valor2": "1"},
                       {"valor1": "1", "operador": "+", "valor2": "1,5"}]:
            with self.subTest(campos=campos):
                resposta = self.calcular(**campos)
                self.assertEqual(resposta.status_code, 400)
                self.assertIn("Informe dois números válidos", resposta.text)
                self.assertEqual(Formulario(resposta.text).campos["resultado"]["value"], "")

    def test_operador_invalido_ou_ausente(self):
        for operador in ["", "%", "**"]:
            with self.subTest(operador=operador):
                resposta = self.calcular(valor1="1", operador=operador, valor2="2")
                self.assertEqual(resposta.status_code, 400)
                self.assertIn("Escolha um operador válido", resposta.text)

    def test_rejeita_nan_infinito_e_resultado_fora_do_limite(self):
        for valor1, operador, valor2 in [
            ("nan", "+", "1"), ("1", "-", "inf"), ("-inf", "/", "2"),
            ("1e309", "+", "1"), ("1e308", "*", "1e308"),
        ]:
            with self.subTest(valor1=valor1, operador=operador, valor2=valor2):
                resposta = self.calcular(valor1=valor1, operador=operador, valor2=valor2)
                self.assertEqual(resposta.status_code, 400)
                self.assertEqual(Formulario(resposta.text).campos["resultado"]["value"], "")

    def test_erro_preserva_e_escapa_os_campos(self):
        valor = '"><script>alert(1)</script>'
        resposta = self.calcular(valor1=valor, operador="+", valor2="7")
        self.assertEqual(resposta.status_code, 400)
        campos = Formulario(resposta.text).campos
        self.assertEqual(campos["valor1"]["value"], valor)
        self.assertEqual(campos["operador"]["value"], "+")
        self.assertEqual(campos["valor2"]["value"], "7")
        self.assertNotIn("<script>", resposta.text)
        self.assertIn('role="alert"', resposta.text)

    def test_novo_envio_valido_apos_erro(self):
        self.assertEqual(self.calcular(valor1="1", operador="/", valor2="0").status_code, 400)
        resposta = self.calcular(valor1="1", operador="/", valor2="4")
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(float(Formulario(resposta.text).campos["resultado"]["value"]), 0.25)
        self.assertNotIn('role="alert"', resposta.text)


if __name__ == "__main__":
    unittest.main()
