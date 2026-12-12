# Ativa os hooks do projeto (rodar uma vez em cada computador, na raiz do repositório).
# Requer o git no PATH; se usar só o GitHub Desktop, rode no terminal do próprio Desktop.
git config core.hooksPath .githooks
Write-Host "Hooks ativados: o commit passa a ser verificado por scripts/verificar_segredos.py"
