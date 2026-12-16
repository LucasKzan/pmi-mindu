# SIGWEB / PMI-Mindu

Plataforma web de monitoramento hidrológico da sub-bacia do Igarapé do Mindu, em Manaus (AM).

Site: https://pmi-mindu.vercel.app

> **Aviso.** O SIGWEB é uma ferramenta de apoio à informação e à pesquisa. Ele não substitui os alertas oficiais da Defesa Civil (telefone 199) nem do Corpo de Bombeiros (193).

## Para que serve

O Igarapé do Mindu atravessa bairros densamente povoados de Manaus, e muitos moradores ficam expostos a alagamentos, tanto pela chuva local quanto pela subida do Rio Negro. O projeto junta, numa só tela, três coisas:

1. **Situação atual.** Cota do Rio Negro, chuva, previsão e condição do ar, vindas de fontes públicas e atualizadas automaticamente.
2. **Onde o risco é maior.** Setores de risco mapeados pelo SGB/CPRM, domicílios sujeitos a inundação e a desigualdade de exposição entre os bairros da bacia.
3. **O que a população está vendo.** Moradores enviam relatos de alagamento com localização; uma curadoria os confere antes de entrarem no mapa público.

A bacia tem 64,85 km², com 175,3 km de drenagem mapeada, 79 setores de risco (29.332 moradores expostos) e 17.964 domicílios georreferenciados em área sujeita a inundação.

## O que dá para fazer

**Na visão pública**
- Ver o mapa da bacia com camadas de risco, drenagem, bairros e relatos aprovados.
- **Simular cenários:** informar uma cota do Rio Negro e uma chuva e ver quais setores e quantos domicílios seriam atingidos.
- Ver o prognóstico para as próximas horas e os laudos de cada setor de risco.
- Baixar os dados em CSV, GeoJSON, Shapefile, GeoPackage ou KML.
- Gerar um boletim situacional em PDF.
- Relatar um alagamento marcando o ponto no mapa.
- Receber alertas pelo canal do Telegram.

**Na área restrita (`/adm`)**
- Conferir, aprovar, rejeitar ou encerrar relatos.
- Publicar um alerta oficial e disparar boletins no Telegram.
- Exportar os relatos e consultar o histórico.

## Como funciona

```
 Fontes públicas ──► API (FastAPI) ◄──► Site (Next.js + mapa Leaflet)
 ANA, Open-Meteo,       │   │
 INMET, NASA FIRMS, OSM │   └──► Bot do Telegram (alertas e recebimento de relatos)
                        │
                        ├──► Banco SQLite (relatos moderados, histórico de alertas)
                        └──► Dados geográficos tratados (GeoJSON, JSON)
```

- **API (`backend/api`).** Escrita em Python com FastAPI. Consulta as fontes externas, calcula o diagnóstico, atende o site, guarda os relatos num banco SQLite e conversa com o Telegram.
- **Site (`frontend/sigweb-dashboard`).** Next.js e React. O mapa (Leaflet) roda numa página própria, embutida no site e controlada por mensagens entre as duas.
- **Dados (`data/`).** Três áreas: `raw` (originais preservados), `processed` (tratados e recortados para a bacia) e `products` (produtos finais, com catálogo de metadados ISO 19115 e tabela de linhagem). O site publicado lê as cópias em `frontend/sigweb-dashboard/public/data`.
- **Análises (`analysis`).** Scripts que transformam os dados originais nos produtos finais.

### Ideias técnicas centrais

- **Cota efetiva e diagnóstico.** O sistema combina a cota do Rio Negro (estação ANA 14990000, Porto de Manaus) com a chuva para estimar a cota que atinge cada setor e listar os setores e domicílios em situação crítica.
- **Modelo HAND.** A altura de cada ponto sobre a drenagem mais próxima (*Height Above Nearest Drainage*) é usada como indicador de suscetibilidade. É uma estimativa por altimetria, **não** uma modelagem hidráulica completa.
- **Dado indisponível não é inventado.** Se uma fonte externa falha, o campo aparece como "indisponível". O sistema nunca preenche com valores fixos ou aleatórios.
- **Cenário simulado é sempre identificado.** Telas e boletim avisam quando os números vêm de uma simulação, e não do tempo real.
- **Ciência cidadã com curadoria.** Todo relato entra como pendente. Uma triagem automática compara o ponto com as áreas de risco e atribui um grau de confiança, e uma pessoa decide se ele vai ao mapa.

### Fontes de dados

| Fonte | Uso |
|---|---|
| ANA (estação 14990000) | cota do Rio Negro |
| Open-Meteo e INMET | chuva, previsão e condição do tempo |
| SGB/CPRM | setores de risco |
| IBGE (Censo 2022) | bairros e malhas territoriais |
| MapBiomas | cobertura e supressão da vegetação |
| NASA FIRMS (satélite NOAA-20, VIIRS 375 m) | focos de calor |
| OpenStreetMap | infraestrutura |

## Privacidade e segurança

- Relatos de moradores só entram no mapa depois de aprovados. O número de telefone nunca é guardado completo.
- Fotos enviadas pelo Telegram são conferidas, gravadas sem metadados e só ficam públicas após a aprovação.
- A área `/adm` exige senha definida no servidor e limita tentativas. Ações de moderação ficam registradas.
- Senhas e o token do bot ficam apenas em variáveis de ambiente, nunca no código.

## Limitações

- Os resultados dependem da qualidade e da disponibilidade das fontes externas.
- Os setores de risco do SGB/CPRM são mapeamentos de suscetibilidade, não manchas observadas de eventos.
- As estimativas por altimetria não substituem estudo hidráulico nem vistoria técnica.

## Como rodar no computador

Requisitos: Python 3.12 e Node.js.

```powershell
# Dependências
pip install -r backend/requirements.txt
cd frontend/sigweb-dashboard; npm ci; cd ../..

# Configuração: copie backend/.env.example para backend/.env e preencha
#   SIGWEB_ADMIN_KEY   senha do /adm (mínimo de 8 caracteres)
#   TELEGRAM_BOT_TOKEN token do bot (opcional)

# Execução (ou use iniciar.bat)
python backend/api/main.py
npm --prefix frontend/sigweb-dashboard run dev
```

Abra http://localhost:3000. A área restrita fica em http://localhost:3000/adm.

Testes: `python -m unittest discover -s tests`

## Estrutura

| Pasta | Conteúdo |
|---|---|
| `backend/` | API FastAPI |
| `frontend/sigweb-dashboard/` | site (Next.js) e mapa |
| `data/` | dados originais, tratados e produtos finais |
| `analysis/` | scripts de processamento dos dados |
| `docs/` | documentação (veja `docs/README.md`) |
| `tests/` | testes automatizados |
| `infra/` | modelo futuro de banco PostgreSQL/PostGIS (não usado hoje) |

## Documentação

O [índice da documentação](docs/README.md) indica qual documento serve a cada leitor: manual de operação, dicionário de dados e metodologia, dossiê técnico, pacote de replicação e relatório para a banca.

## Autoria

Adrielly Amaral e Lucas Kzan.

