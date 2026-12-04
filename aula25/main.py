from math import isfinite
from pathlib import Path

from fastapi import FastAPI, Form
from fastapi.requests import Request
from fastapi.templating import Jinja2Templates

app_web = FastAPI()
paginas = Jinja2Templates(directory=str(Path(__file__).resolve().parent / "paginas"))


@app_web.get("/")
async def index(request: Request):
    return paginas.TemplateResponse(
        request=request, name="calculadora.html",
        context={"resultado": 0, "valor1": "", "valor2": "", "operador": ""},
    )


@app_web.post("/calcular")
async def calcular(
    request: Request,
    valor1: str = Form(""),
    operador: str = Form(""),
    valor2: str = Form(""),
):
    contexto = {"valor1": valor1, "valor2": valor2, "operador": operador, "resultado": ""}
    erro = None
    try:
        primeiro, segundo = float(valor1), float(valor2)
        if not (isfinite(primeiro) and isfinite(segundo)):
            erro = "Informe dois números finitos."
        elif operador not in {"+", "-", "*", "/"}:
            erro = "Escolha um operador válido: +, -, * ou /."
        elif operador == "/" and segundo == 0:
            erro = "Não é possível dividir por zero."
        else:
            if operador == "+":
                resultado = primeiro + segundo
            elif operador == "-":
                resultado = primeiro - segundo
            elif operador == "*":
                resultado = primeiro * segundo
            else:
                resultado = primeiro / segundo
            if isfinite(resultado):
                contexto["resultado"] = resultado
            else:
                erro = "O resultado excede o limite numérico."
    except ValueError:
        erro = "Informe dois números válidos, usando ponto para decimais."

    contexto["erro"] = erro
    return paginas.TemplateResponse(
        request=request, name="calculadora.html", context=contexto,
        status_code=400 if erro else 200,
    )
