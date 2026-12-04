# Calculadora FastAPI

A página envia os valores para `POST /calcular`. O servidor aceita os operadores
`+`, `-`, `*` e `/`, incluindo números negativos e decimais com ponto.

A partir da raiz do clone HBR, em um ambiente virtual:

```bash
python -m pip install -r aula25/requirements-test.txt
python -m pip install uvicorn
python -m uvicorn aula25.main:app_web --reload
```

Abra <http://localhost:8000>. O template é localizado a partir de `main.py`,
sem depender da pasta de trabalho do processo.

## Comportamento

- Cálculo válido: HTTP 200 e resultado no próprio formulário.
- Campos vazios/não numéricos, operador inválido, divisão por zero ou resultado
  não finito: HTTP 400 e mensagem de erro.
- Os valores preenchidos são mantidos e escapados pelo Jinja2 após o erro.
- O campo de resultado é somente leitura.
- Usa números de ponto flutuante; não é uma calculadora financeira de precisão decimal.

## Testes HTTP

```bash
python -m unittest discover -s tests -p "test_calculadora.py" -v
```

Os oito testes usam o TestClient do FastAPI e renderizam o template real,
sem iniciar servidor externo nem acessar banco. Cobrem as quatro operações,
valores negativos/decimais, entradas ausentes ou inválidas, divisão por zero,
NaN/infinito/overflow, escape e preservação do formulário e reenvio após erro.

Validado com Python 3.12.10, FastAPI 0.115.12, Starlette 0.46.2,
HTTPX 0.28.1, Jinja2 3.1.6 e python-multipart 0.0.20.
