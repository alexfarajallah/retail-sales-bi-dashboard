Set-Location -LiteralPath $PSScriptRoot
$python = (Get-Command python -ErrorAction SilentlyContinue).Source
if (-not $python) {
    $python = "C:\Python312\python.exe"
}
& $python -m streamlit run src\dashboard.py --server.headless true --server.port 8501
