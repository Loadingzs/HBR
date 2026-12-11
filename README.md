# 🐍 HBR — Estudos de desenvolvimento web com Python

Exercícios e pequenas aplicações para praticar rotas, formulários, templates, sessões e integração com MySQL usando **Flask e FastAPI**.

## O que há no repositório

| Pasta | Conteúdo | Situação |
| --- | --- | --- |
| `Sistema_de_Gerenciamento_Pets/` | Login, cadastro e listagem de pets com Flask | Aplicação independente; dados em memória |
| `aula25/` | Página de calculadora com FastAPI e Jinja2 | Exercício de renderização de template |
| `aula25_exercicio/` | Login com sessão e consulta ao MySQL | Exige banco `aula25` e tabela `tb_administracao` |
| `aula26/` | Consultas escolares e relatórios com FastAPI | Exercício parcial; faltam templates usados pelas rotas |

## Tecnologias

Python · Flask · FastAPI · Jinja2 · MySQL Connector/Python · HTML

## Executar o gerenciador de pets

Com Python, pip e Git instalados:

```bash
git clone https://github.com/Loadingzs/HBR.git
cd HBR
python -m venv .venv
```

Ative o ambiente no PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

No Linux/macOS, use `source .venv/bin/activate`.

```bash
python -m pip install flask
cd Sistema_de_Gerenciamento_Pets
python main.py
```

Acesse <http://localhost:5000>. Para o exercício local, o login demonstrativo definido em `main.py` é `admin` / `1234`.

Cadastre um pet e confira a listagem. Os registros ficam na lista `PETS` e são perdidos quando o processo reinicia. O nome é obrigatório também no servidor; se estiver vazio ou contiver apenas espaços, o formulário mostra o erro e preserva os demais campos.

## Testes do cadastro de pets

Com Flask instalado, execute a partir da raiz de `HBR/`:

```bash
python -m unittest discover -s tests -p "test_*.py" -v
```

Os sete testes HTTP usam sessões e registros sintéticos, sem servidor externo ou banco.
Verificam nome ausente/vazio/em branco, preservação e escape dos valores após erro,
cadastros válidos com campos opcionais, correção do formulário e bloqueio sem sessão.
A aplicação de teste e a lista `PETS` ficam isoladas dos dados de uma instância em uso.

## Executar os exercícios FastAPI

No mesmo ambiente virtual:

```bash
python -m pip install fastapi uvicorn jinja2 python-multipart mysql-connector-python itsdangerous
```

Execute cada exercício separadamente; interrompa o anterior com `Ctrl+C`.

**Página da calculadora:** a partir da pasta que contém o clone `HBR/`, execute:

```bash
python -m uvicorn HBR.aula25.main:app_web --reload
```

A calculadora implementa soma, subtração, multiplicação e divisão em `POST /calcular`, com mensagens para entradas inválidas e divisão por zero. O caminho do template é relativo ao arquivo Python. Para execução a partir da raiz do clone e testes HTTP, veja [a documentação da calculadora](aula25/README.md).

**Login com MySQL:** a partir da raiz de `HBR/`:

```bash
cd aula25_exercicio
python -m uvicorn main:app_web --reload
```

Antes, ajuste a conexão em `main.py` e prepare a tabela `tb_administracao` no banco `aula25`, com as colunas `login` e `password`. Esse exercício compara a senha com MD5; o esquema desse banco não está incluído.

**Consultas escolares:** a partir da raiz de `HBR/`:

```bash
python -m uvicorn aula26.main:app_web --reload
```

Importe `aula26/db.sql` no MySQL e ajuste a conexão em `aula26/main.py`. O acesso será em <http://localhost:8000>.

## Limites atuais e próximos passos

Os itens sobre ausência de dependências e testes abaixo se referem aos demais exercícios; a calculadora já possui instruções, dependências e testes próprios.

- `aula26/` inclui apenas `aluno.html`; as outras páginas referenciadas precisam ser adicionadas para completar o fluxo.
- Os exercícios usam credenciais e chaves de sessão definidas no código. São exemplos de estudo; autenticação e configuração precisam evoluir antes de um uso real.
- Ainda não há arquivo de dependências. A suíte atual cobre o cadastro de pets; os exercícios FastAPI e a integração MySQL ainda precisam de testes.

Este repositório registra a evolução dos estudos; cada pasta tem seu próprio ponto de entrada.

## Autor

**Maykon Dias** · [GitHub](https://github.com/Loadingzs) · [LinkedIn](https://www.linkedin.com/in/maykondias/)
