# Privacidade e retenção (LGPD; ISO/IEC 27002, 5.34, 8.10 e 8.11)

## O que é coletado e por quê

| Dado | Origem | Para quê | Quem vê |
|---|---|---|---|
| Localização do alagamento | formulário ou Telegram | mapear o evento | público, após aprovação |
| Bairro, nível da água, descrição | formulário ou Telegram | idem | público, após aprovação |
| Foto | Telegram | conferir o relato | ADM; público após aprovação |
| 4 dígitos do telefone (opcional) | formulário | distinguir envios | só ADM |
| 4 últimos dígitos do chat (`TG-1234`) | Telegram | idem | só ADM |
| Identificador e nome do chat | Telegram (bot) | enviar alertas | só ADM |
| IP | acesso à API | limitar abuso, auditoria | mascarado nos logs |

Não há cookies, rastreadores nem perfil de usuário. Os mapas de fundo (ArcGIS, INPE) e o gerador de QR Code (api.qrserver.com) recebem o IP do visitante, como qualquer site que carrega conteúdo externo.

## Base legal (proposta, a confirmar com a instituição)
Legítimo interesse e proteção da vida e da incolumidade física (art. 7º, VII e IX) para relatos de alagamento, com aviso no formulário. Pesquisa (art. 7º, IV) se o projeto for vinculado a órgão de pesquisa.

## Compartilhamento
Hospedagem (Render, Vercel) e mensagens (Telegram). Esses provedores podem processar dados fora do Brasil.

## Prazo de guarda: 1 ano

Aplicado automaticamente pela API (na subida e uma vez por dia; `backend/api/retencao.py`). O prazo pode ser mudado em `RETENCAO_DIAS` (padrão 365, mínimo 30).

| Após 1 ano | O que acontece |
|---|---|
| Relato | apaga descrição, dígitos e foto; localização arredondada para cerca de 1 km |
| Histórico de alertas enviados | apaga o texto da mensagem |
| Auditoria do ADM | apaga o IP |
| Bairro, data e nível | ficam, sem identificar a pessoa, para estatística |

A anonimização não tem volta.

**O que o automático não alcança**
- **Backups:** apagar os arquivos `.zip` com mais de 1 ano.
- **Telegram:** mensagens já publicadas no canal continuam lá; apagar manualmente se pedido.
- **Inscritos do bot:** ficam guardados até serem removidos manualmente.

Se o prazo mudar, atualizar também o aviso do formulário (`componentes/paineis/Cidadao.js`).

## Direitos do titular (art. 18)
O morador pode pedir confirmação, acesso, correção e exclusão.

**Ainda não há canal publicado para esses pedidos.** Isso precisa ser resolvido antes do uso pela população. Quando houver um pedido: localizar o relato no `/adm`, arquivar ou corrigir, apagar a foto e a descrição, e responder em até 15 dias.

## Aviso exibido no formulário
> Guardamos o local, o bairro, o nível da água, a descrição e, se informados, os 4 dígitos do telefone. Depois de aprovado, o relato aparece no mapa público (sem o telefone). Após 1 ano, apagamos a descrição e os dígitos e deixamos só o local aproximado. Não escreva nomes, telefones nem o número de casas na descrição.

No bot do Telegram, o comando `/privacidade` mostra um aviso equivalente, citado na mensagem de ajuda e na confirmação do relato.

**Falta:** prazo de guarda para os inscritos do bot (identificador e nome), que hoje não são apagados automaticamente.
