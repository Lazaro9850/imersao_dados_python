# Salários na Área de Dados

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-150458?logo=pandas&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-3F4F75?logo=plotly&logoColor=white)

Dashboard interativo para explorar **133 mil registros** de salários em cargos de dados e tecnologia, de 2020 a 2025.

![Dashboard com filtros, indicadores e gráficos de salários](docs/dashboard.png)

## O que dá para explorar

- Filtros por ano, senioridade, tipo de contrato e tamanho da empresa
- Cargos mais bem pagos e distribuição dos salários
- Evolução salarial por senioridade
- Proporção de trabalho presencial, remoto e híbrido
- Mapa com a mediana de qualquer cargo em cada país
- Download dos dados filtrados em CSV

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
├── app.py                  interface: filtros, indicadores e gráficos
├── dados.py                leitura do CSV e cálculos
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
- **Mínimo de registros**: um cargo só entra no ranking com 30 registros ou mais, e um país só entra no mapa com 5. Assim,
  um único salário fora da curva não chega ao topo.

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
