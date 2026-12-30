# Salários na Área de Dados

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-150458?logo=pandas&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-3F4F75?logo=plotly&logoColor=white)

Dashboard interativo para explorar **133 mil registros** de salários em cargos de dados e tecnologia, de 2020 a 2025.

![Página com a mediana salarial, a distribuição, a evolução por senioridade e as listas de cargos e países](docs/dashboard.png)

## O que dá para explorar

- **A resposta primeiro**: escolha cargo, país e senioridade e leia quanto se ganha, com a faixa mais comum
- **Compare o seu salário** com o dos registros escolhidos
- Evolução ano a ano de júnior, pleno, sênior e executivo
- Cargos e países onde se ganha mais, com o Brasil como referência
- Filtros por ano, modalidade, contrato e tamanho da empresa
- Download dos dados filtrados em CSV

Funciona no celular e acompanha o tema claro ou escuro do sistema.

## Alguns resultados

- A mediana geral é de **US$ 146 mil** por ano. A média é maior, US$ 158 mil, puxada pelos salários mais altos.
- Em 2025, a mediana de um profissional sênior (US$ 160 mil) é quase o dobro da de um júnior (US$ 85 mil).
- **79%** dos registros são de trabalho presencial e 21% de remoto. O híbrido não chega a 1%.

## Como executar

Você precisa de Python 3.11 ou mais novo.

```bash
git clone https://github.com/Lazaro9850/imersao_dados_python.git
cd imersao_dados_python

python -m venv .venv
.venv\Scripts\activate          # Linux e macOS: source .venv/bin/activate

pip install -r requirements.txt
streamlit run app.py
```

O dashboard abre em `http://localhost:8501`.

## Estrutura

```
├── app.py                  a página: filtros, resposta e organização dos gráficos
├── graficos.py             desenho dos gráficos e cores
├── dados.py                leitura do CSV e cálculos
├── .streamlit/config.toml  tema claro e escuro
├── dataframe_dados.csv     base de dados
└── tests/                  testes dos cálculos e da interface
```

Para rodar os testes:

```bash
pip install -r requirements-dev.txt
pytest
```

## Decisões de análise

- **Mediana em vez de média** nos gráficos, porque poucos salários muito altos distorcem a média.
- **Mínimo de registros**: um cargo só entra no ranking com 30 registros ou mais, e um país, com 10. Assim,
  um único salário fora da curva não chega ao topo.

- **Faixa em vez de um número só**: a barra de cada cargo ou país mostra onde está a metade central das pessoas.
- **Lista em vez de mapa** nos países: no mapa, países pequenos sumiam e comparar tons de cor era difícil.

## Limitações dos dados

- Cerca de **90%** dos registros são de quem mora nos Estados Unidos. Os valores gerais não representam o Brasil.
- Pouco mais da metade das linhas é idêntica a outra. A base não tem identificador, então não dá para saber se são
  repetições ou pessoas com o mesmo cargo e salário. Todas foram mantidas.
- 2020 e 2021 têm menos de 300 registros somados; as variações nesses anos dizem pouco.

## Créditos

Projeto iniciado na **Imersão Dados com Python**, da Alura, a partir do
[dashboard feito em aula](https://github.com/vqrca/dashboard_salarios_dados). Depois da imersão, separei os cálculos da
interface, corrigi erros nos filtros, criei novas análises e escrevi os testes.

## Autor

**Lázaro Gabriel** · [GitHub](https://github.com/Lazaro9850) · [LinkedIn](https://www.linkedin.com/in/l%C3%A1zaro-cardoso-8513a1369/)
