# Política de segurança da informação

## Objetivos
1. **Confidencialidade:** dados de moradores e segredos só acessíveis a quem precisa.
2. **Integridade:** nenhum relato ou alerta chega ao público sem conferência; nenhum dado é inventado.
3. **Disponibilidade:** o site e a API respondem, e é possível recuperar os relatos a partir de um backup.

## Regras

### Segredos e acesso
- Senhas e tokens ficam só em variáveis de ambiente (`backend/.env` local ou painel do provedor). Nunca no código, no Git ou em conversas.
- Não existe senha padrão. A senha do ADM tem no mínimo 8 caracteres; recomenda-se 16 ou mais.
- Contas do GitHub, Render, Vercel e Telegram usam autenticação em dois fatores.
- Quem deixa o projeto perde o acesso: trocar a senha do ADM e o token do bot.

### Dados pessoais
- Coletar só o necessário. Guardar pelo prazo definido em [07_PRIVACIDADE_E_RETENCAO.md](07_PRIVACIDADE_E_RETENCAO.md).
- Banco, fotos e backups nunca vão para o Git.
- Em testes, usar apenas dados fictícios.

### Publicação e desenvolvimento
- Todo relato entra como pendente e é moderado por uma pessoa.
- Dado externo indisponível aparece como "indisponível".
- Mudança vai para produção somente com os testes e verificações verdes (ver [06_OPERACAO_E_DEVSECOPS.md](../06_OPERACAO_E_DEVSECOPS.md)).
- Dependências com falha conhecida são atualizadas: críticas e altas em até 15 dias.

### Incidentes
- Suspeita de vazamento ou invasão segue o plano de [06_INCIDENTES_E_CONTINUIDADE.md](06_INCIDENTES_E_CONTINUIDADE.md). Avisar a equipe é obrigatório, mesmo sem certeza.

## Exceções
Uma regra só é dispensada por decisão da equipe, registrada no registro de riscos com o motivo e a data de revisão.
