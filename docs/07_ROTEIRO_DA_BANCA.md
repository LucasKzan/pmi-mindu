# Roteiro da banca

Apresentação no projetor, com o computador transmitindo a tela. Duração sugerida: 8 minutos.

## Antes (no dia)
1. 10 minutos antes, abrir https://pmi-mindu.vercel.app e esperar os valores do topo aparecerem. O servidor gratuito adormece e a primeira resposta pode levar até 1 minuto. Deixar a aba aberta.
2. Tela cheia (`F11`) e zoom do navegador em 100% (`Ctrl+0`). Se o fundo da sala não ler, `Ctrl` e `+`.
3. Abrir `/adm` em outra aba e entrar **antes** de projetar. Não digitar a senha na tela projetada.
4. Fechar notificações, e-mail e mensageiros.

## Demonstração
| Min | Endereço | O que mostrar |
|---|---|---|
| 1 | `/` | o problema e os seis módulos |
| 2 | `/?tela=mapa` | bacia, drenagem, setores de risco; buscar um bairro |
| 3 | `/?tela=prognostico` | nível do Rio Negro, chuva e previsão; dizer de onde vem cada número |
| 4 | `/?tela=simulador` | elevar a cota e a chuva; é uma simulação, não uma previsão |
| 5 | `/?tela=graficos` | comparação entre alto, médio e baixo curso |
| 6 | `/?tela=dados` | download das camadas (CSV, GeoJSON, GPKG, SHP, KML) |
| 7 | `/?tela=relatar` | o relato do morador e o aviso de privacidade |
| 8 | `/adm` | triagem do relato e a aba Auditoria |

**Cuidado:** na aba Telegram do `/adm`, o envio vai para o canal público de verdade. Há um pedido de confirmação; não confirmar durante o ensaio. Um relato de teste enviado no site publicado fica no banco: arquivar depois.

## Plano sem internet
Rodar no próprio computador, preparado **na véspera** (com internet, para instalar as dependências).

```powershell
cd backend\api; python -m uvicorn main:app --port 8000
```

Em outra janela:

```powershell
cd frontend\sigweb-dashboard; npm run build; npm start
```

Abrir http://localhost:3000.

Sem internet, o esperado é:
- as camadas da bacia continuam desenhadas, porque os arquivos estão no computador;
- o mapa de fundo (ruas e satélite) fica em branco;
- Rio Negro, chuva, ar e focos de calor aparecem como "indisponível".

**Este plano ainda não foi ensaiado com a rede desligada.** Ensaiar uma vez antes da banca. Como último recurso, levar capturas de tela ou um vídeo curto da demonstração.

## Perguntas prováveis
| Pergunta | Resposta curta |
|---|---|
| É um alerta oficial? | Não. É informativo; o alerta oficial é da Defesa Civil. |
| Os dados são em tempo real? | Rio, chuva e ar vêm de fontes externas, com cache de poucos minutos. Se a fonte falha, aparece "indisponível". |
| E a privacidade de quem relata? | Aviso no formulário, moderação antes de publicar e anonimização após 1 ano. |
| Segue a ISO 27001? | Os documentos se alinham às normas; não há certificação. |

## Ficou para depois
- Canal de contato para pedidos de titulares de dados (antes do uso pela população).
- Armazenamento persistente no Render, rotina de backup e monitor de disponibilidade.
- Licença do repositório e regras obrigatórias da `main`.
- Uso sem internet como aplicativo (hoje o celular só adiciona o atalho à tela inicial).
