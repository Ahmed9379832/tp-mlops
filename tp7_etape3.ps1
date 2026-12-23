# TP 7 - Etape 3 : demonstration de l'arret automatique sur la regle de qualite
# Prerequis : le serveur Prefect tourne dans un autre terminal (python -m prefect server start)
$py = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
Set-Location $PSScriptRoot

Write-Host "`n=== 1/2 : modele degrade (max_depth 2) -> le workflow DOIT echouer ===" -ForegroundColor Yellow
(Get-Content params.yaml) -replace 'max_depth: 12', 'max_depth: 2' | Set-Content -Encoding ascii params.yaml
& $py flow_mlops.py
Write-Host "`n>>> Echec attendu ci-dessus (modele refuse). Capture la page Runs maintenant." -ForegroundColor Yellow

Write-Host "`n=== 2/2 : retour a max_depth 12 -> le workflow DOIT reussir ===" -ForegroundColor Green
(Get-Content params.yaml) -replace 'max_depth: 2', 'max_depth: 12' | Set-Content -Encoding ascii params.yaml
& $py flow_mlops.py
Write-Host "`n>>> Termine. params.yaml est revenu a max_depth 12." -ForegroundColor Green
