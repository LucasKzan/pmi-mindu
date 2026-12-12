# Declaração de Aplicabilidade (ISO/IEC 27001, 6.1.3 d)

Controles do Anexo A da ISO/IEC 27001:2022. Os nomes estão abreviados; o texto oficial é o da norma.

**Situação:** ✅ implementado · 🟡 parcial · ⬜ não implementado · ➖ não se aplica.

## 5. Organizacionais

| Controle | Tema | Situação | Evidência ou justificativa |
|---|---|---|---|
| 5.1 | Políticas | ✅ | 02_POLITICA_DE_SEGURANCA |
| 5.2 | Papéis e responsabilidades | 🟡 | 01; sem pessoas nomeadas |
| 5.3 | Segregação de funções | 🟡 | equipe pequena; compensado por CI e auditoria |
| 5.4 | Responsabilidade da direção | 🟡 | decisões da equipe, sem rito formal |
| 5.5 | Contato com autoridades | 🟡 | Defesa Civil e ANPD citadas em 06 |
| 5.6 | Grupos de interesse especial | ⬜ | |
| 5.7 | Inteligência de ameaças | 🟡 | alertas do Dependabot e CodeQL |
| 5.8 | Segurança em projetos | ✅ | cronograma de segurança, testes por correção |
| 5.9 | Inventário de ativos | ✅ | 03 |
| 5.10 | Uso aceitável | 🟡 | regras em 02 |
| 5.11 | Devolução de ativos | ➖ | sem equipamentos cedidos |
| 5.12 | Classificação | ✅ | 03 |
| 5.13 | Rotulagem | 🟡 | classe no inventário, não em cada arquivo |
| 5.14 | Transferência de informação | ✅ | HTTPS; backup exige login |
| 5.15 | Controle de acesso | ✅ | rotas ADM exigem sessão (`tests/test_autenticacao_adm.py`) |
| 5.16 | Gestão de identidade | ⬜ | uma única senha ADM compartilhada |
| 5.17 | Informação de autenticação | ✅ | sem senha padrão, mínimo de 8, fora do código |
| 5.18 | Direitos de acesso | 🟡 | revogação pela troca da senha; sem revisão periódica registrada |
| 5.19 | Segurança com fornecedores | 🟡 | lista em 03; aceitos os termos padrão |
| 5.20 | Segurança em contratos | ⬜ | planos gratuitos, sem contrato negociável |
| 5.21 | Cadeia de suprimento de TI | ✅ | versões fixas, Dependabot, auditorias no CI |
| 5.22 | Monitoramento de fornecedores | ⬜ | |
| 5.23 | Serviços em nuvem | 🟡 | 03 e 07; região de hospedagem a confirmar |
| 5.24 | Preparação para incidentes | ✅ | 06 |
| 5.25 | Avaliação de eventos | ✅ | 06, classificação |
| 5.26 | Resposta a incidentes | ✅ | 06, roteiros |
| 5.27 | Aprendizado com incidentes | ✅ | 06, registro pós-incidente |
| 5.28 | Coleta de evidências | 🟡 | logs e auditoria; retenção limitada no provedor |
| 5.29 | Segurança durante interrupção | 🟡 | 06 |
| 5.30 | Prontidão de TIC | 🟡 | backup testado; sem agendamento |
| 5.31 | Requisitos legais | 🟡 | LGPD em 07 |
| 5.32 | Propriedade intelectual | 🟡 | autoria no README; licença não definida |
| 5.33 | Proteção de registros | 🟡 | auditoria no banco, sujeito ao disco temporário |
| 5.34 | Privacidade e dados pessoais | 🟡 | 07; falta canal para o titular |
| 5.35 | Revisão independente | ⬜ | |
| 5.36 | Conformidade com políticas | 🟡 | CI verifica parte das regras |
| 5.37 | Procedimentos documentados | ✅ | `docs/06_OPERACAO_E_DEVSECOPS.md` |

## 6. Pessoas

| Controle | Tema | Situação | Evidência ou justificativa |
|---|---|---|---|
| 6.1 | Seleção | ➖ | projeto acadêmico, sem contratação |
| 6.2 | Termos de trabalho | ➖ | idem |
| 6.3 | Conscientização | ⬜ | ler a política ao entrar na equipe |
| 6.4 | Processo disciplinar | ➖ | idem |
| 6.5 | Saída ou mudança de função | ✅ | regra em 02: trocar senha e token |
| 6.6 | Confidencialidade | ⬜ | recomendado para novos operadores ADM |
| 6.7 | Trabalho remoto | 🟡 | todo o trabalho é remoto; vale a regra 8.1 |
| 6.8 | Comunicação de eventos | 🟡 | 02 e 06; sem canal público |

## 7. Físicos

Não há sala de servidores nem instalação própria: os controles físicos da infraestrutura são dos provedores de nuvem.

| Controle | Tema | Situação | Evidência ou justificativa |
|---|---|---|---|
| 7.1 a 7.6 | Perímetro, entrada, salas, monitoramento, ameaças ambientais, áreas seguras | ➖ | provedores de nuvem |
| 7.7 | Mesa e tela limpas | 🟡 | bloquear o computador ao sair |
| 7.8 | Proteção de equipamentos | 🟡 | computadores pessoais da equipe |
| 7.9 | Ativos fora das instalações | 🟡 | idem |
| 7.10 | Mídias de armazenamento | 🟡 | backups em local privado (06 da operação) |
| 7.11 a 7.13 | Energia, cabeamento, manutenção | ➖ | provedores de nuvem |
| 7.14 | Descarte seguro | 🟡 | apagar backups vencidos antes de descartar o equipamento |

## 8. Tecnológicos

| Controle | Tema | Situação | Evidência ou justificativa |
|---|---|---|---|
| 8.1 | Dispositivos dos usuários | 🟡 | senha e atualizações a cargo de cada um |
| 8.2 | Acesso privilegiado | 🟡 | só o ADM; conta única |
| 8.3 | Restrição de acesso à informação | ✅ | foto pendente só com sessão ou link assinado |
| 8.4 | Acesso ao código-fonte | ✅ | leitura pública; escrita restrita no GitHub |
| 8.5 | Autenticação segura | 🟡 | limite de tentativas e sessão de 8 h; sem segundo fator no `/adm` |
| 8.6 | Capacidade | ⬜ | limites do plano gratuito |
| 8.7 | Proteção contra malware | ✅ | upload só de imagem, regravada sem metadados |
| 8.8 | Vulnerabilidades técnicas | ✅ | pip-audit, npm audit, CodeQL, Dependabot |
| 8.9 | Configuração | ✅ | Dockerfile, `.env.example`, `/docs` desligado |
| 8.10 | Exclusão de informação | ✅ | `backend/api/retencao.py` e `tests/test_retencao.py` |
| 8.11 | Mascaramento | ✅ | IP mascarado em logs; anonimização após 1 ano |
| 8.12 | Prevenção de vazamento | ✅ | hook e gitleaks; `.gitignore` |
| 8.13 | Backup | 🟡 | `tests/test_backup.py`; execução manual |
| 8.14 | Redundância | ⬜ | instância única |
| 8.15 | Logs | ✅ | JSON sem dados pessoais (`tests/test_operacao.py`) |
| 8.16 | Monitoramento | ⬜ | rota `/api/saude` pronta; falta o monitor externo |
| 8.17 | Sincronização de relógios | ✅ | feita pelo provedor; banco em UTC |
| 8.18 | Programas utilitários privilegiados | ➖ | sem acesso ao sistema do provedor |
| 8.19 | Instalação de software | ✅ | só pelo Dockerfile |
| 8.20 | Segurança de redes | 🟡 | a cargo do provedor |
| 8.21 | Serviços de rede | ✅ | HTTPS, lista de origens (CORS) |
| 8.22 | Segregação de redes | ➖ | sem rede própria |
| 8.23 | Filtragem web | ➖ | sem rede própria |
| 8.24 | Criptografia | ✅ | TLS em trânsito; HMAC nos links de foto; sem cifragem do banco |
| 8.25 | Desenvolvimento seguro | ✅ | CI e proteção do repositório |
| 8.26 | Requisitos de segurança da aplicação | ✅ | `tests/test_seguranca.py` |
| 8.27 | Arquitetura segura | 🟡 | validação na API; `main.py` ainda concentrado |
| 8.28 | Codificação segura | ✅ | ruff, bandit |
| 8.29 | Testes de segurança | 🟡 | automatizados; sem teste de invasão externo |
| 8.30 | Desenvolvimento terceirizado | ➖ | não há |
| 8.31 | Separação de ambientes | 🟡 | local e produção; sem homologação |
| 8.32 | Gestão de mudanças | 🟡 | Git e CI; exigência de revisão adiada para o fim do projeto |
| 8.33 | Dados de teste | ✅ | testes usam banco temporário e dados fictícios |
| 8.34 | Proteção durante auditorias | ➖ | sem auditoria externa |
