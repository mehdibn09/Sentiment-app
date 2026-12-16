param(
    [Parameter(Mandatory, ParameterSetName='Ajouter')]
    [string]$Fichier,
    [Parameter(ParameterSetName='Ajouter')]
    [switch]$Remplacer,
    [Parameter(Mandatory, ParameterSetName='Retirer')]
    [string]$Retirer,
    [string]$Question
)

if ($Fichier) { $Fichier = (Resolve-Path -LiteralPath $Fichier -ErrorAction Stop).Path }

Push-Location -LiteralPath $PSScriptRoot
try {
    if ($Fichier) {
        $argumentsPython = @('--fichier', $Fichier)
        if ($Remplacer) { $argumentsPython += '--remplacer' }
    } else {
        $argumentsPython = @('--retirer', $Retirer)
    }
    python -m rag.corpus @argumentsPython
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    python -m rag.ingest
    if ($LASTEXITCODE -ne 0) {
        Write-Error "Le corpus a change. Relancez python -m rag.ingest pour synchroniser son index."
        exit $LASTEXITCODE
    }
    if ($Question) {
        python scripts/t5_recherche.py $Question
        if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    }
    python -m rag.eval --recherche
    exit $LASTEXITCODE
} finally {
    Pop-Location
}
