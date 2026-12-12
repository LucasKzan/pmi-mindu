# Escopo, contexto e papéis (ISO/IEC 27001, cláusulas 4 e 5)

## Escopo
Dentro:
- API (`backend/api`) e seu banco SQLite, hospedados no Render.
- Site (`frontend/sigweb-dashboard`), hospedado na Vercel.
- Bot e canal do Telegram.
- Repositório no GitHub, seu CI e os computadores usados para desenvolver.
- Dados geográficos (`data/`) e relatos enviados por moradores.

Fora: a segurança interna dos provedores (Render, Vercel, GitHub, Telegram) e a exatidão das fontes públicas consultadas (ANA, INMET, Open-Meteo, SGB/CPRM, IBGE e outras).

## Contexto
Projeto de pesquisa sobre alagamentos na sub-bacia do Igarapé do Mindu, em Manaus. Usa hospedagem gratuita, equipe pequena e repositório público. **Não é um sistema oficial de alerta** e não substitui a Defesa Civil (199).

## Partes interessadas

| Parte | O que espera |
|---|---|
| Moradores que enviam relatos | privacidade e uso correto do que enviam |
| Público do site | informação correta, com aviso quando faltar dado |
| Banca e orientação acadêmica | rastreabilidade dos dados e do método |
| Defesa Civil, Ministério Público | que a ferramenta não se passe por fonte oficial |
| Autores dos dados originais | que o acervo não seja publicado sem acordo |

## Papéis

| Papel | Quem | Responsabilidades |
|---|---|---|
| Equipe do projeto | autores do SIGWEB | decidir sobre riscos, dados e publicação; tratar incidentes |
| Operador ADM | quem possui a senha de `/adm` | moderar relatos, disparar alertas, baixar backups |
| Desenvolvimento | quem altera o código | seguir a política; só publicar com o CI verde |

Em uma equipe pequena, a mesma pessoa acumula papéis. A separação de funções é, por isso, limitada: a compensação são o CI, a auditoria e o histórico do Git.

**Em aberto:** não há pessoa nomeada como encarregada de dados (LGPD, art. 41) nem canal de contato publicado. Precisa ser definido antes de o sistema ser usado pela população.
