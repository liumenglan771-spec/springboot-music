param(
    [Parameter(Mandatory = $true)]
    [string]$DocxPath,

    [string]$OutDir,

    [string]$PdfPath,

    [double]$Scale = 2.0,

    [int]$TimeoutSeconds = 180,

    [string]$PythonExe,

    [string]$PyDepsPath = (Join-Path $PSScriptRoot 'pydeps')
)

$ErrorActionPreference = 'Stop'

$docxItem = Get-Item -LiteralPath $DocxPath
$docxFullPath = $docxItem.FullName

if (-not $OutDir) {
    $OutDir = Join-Path $docxItem.DirectoryName ($docxItem.BaseName + '.wps_pages')
}
$outDirFullPath = [System.IO.Path]::GetFullPath($OutDir)
New-Item -ItemType Directory -Force -Path $outDirFullPath | Out-Null

if (-not $PdfPath) {
    $PdfPath = Join-Path $outDirFullPath ($docxItem.BaseName + '.pdf')
}
$pdfFullPath = [System.IO.Path]::GetFullPath($PdfPath)

if (-not $PythonExe) {
    $bundledPython = Join-Path $env:USERPROFILE '.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe'
    if (Test-Path -LiteralPath $bundledPython) {
        $PythonExe = $bundledPython
    } else {
        $PythonExe = 'python'
    }
}

if (-not (Test-Path -LiteralPath $PyDepsPath)) {
    throw "pypdfium2 dependency folder not found: $PyDepsPath"
}

$wpsProcessNames = 'wps', 'wpp', 'et', 'ksolaunch', 'wpspdf'
$beforeWpsProcessIds = @(Get-Process -ErrorAction SilentlyContinue |
    Where-Object { $wpsProcessNames -contains $_.ProcessName } |
    Select-Object -ExpandProperty Id)

$exportJob = Start-Job -ScriptBlock {
    param($docxFullPath, $pdfFullPath)

    $ErrorActionPreference = 'Stop'
    $app = $null
    $doc = $null

    try {
        $app = New-Object -ComObject KWPS.Application
        try { $app.Visible = $false } catch {}
        try { $app.DisplayAlerts = 0 } catch {}

        $doc = $app.Documents.Open($docxFullPath, $false, $true)
        $doc.ExportAsFixedFormat($pdfFullPath, 17)
        $doc.Close($false)
        $doc = $null
        $app.Quit()
        $app = $null
    } finally {
        try {
            if ($doc -ne $null) {
                $doc.Close($false)
            }
        } catch {}
        try {
            if ($app -ne $null) {
                $app.Quit()
            }
        } catch {}
    }
} -ArgumentList $docxFullPath, $pdfFullPath

try {
    if (-not (Wait-Job $exportJob -Timeout $TimeoutSeconds)) {
        Stop-Job $exportJob -Force
        throw "WPS PDF export timed out after $TimeoutSeconds seconds."
    }

    Receive-Job $exportJob | Out-Null
} finally {
    Remove-Job $exportJob -Force -ErrorAction SilentlyContinue

    Start-Sleep -Seconds 1
    $afterWpsProcesses = @(Get-Process -ErrorAction SilentlyContinue |
        Where-Object { $wpsProcessNames -contains $_.ProcessName })
    $newWpsProcesses = @($afterWpsProcesses | Where-Object { $beforeWpsProcessIds -notcontains $_.Id })
    foreach ($process in $newWpsProcesses) {
        try {
            Stop-Process -Id $process.Id -Force -ErrorAction Stop
        } catch {}
    }
}

if (-not (Test-Path -LiteralPath $pdfFullPath)) {
    throw "WPS export did not create PDF: $pdfFullPath"
}

Get-ChildItem -LiteralPath $outDirFullPath -Filter 'page-*.png' -File -ErrorAction SilentlyContinue |
    Remove-Item -Force

$renderPython = @'
import sys
from pathlib import Path

pydeps_path = Path(sys.argv[1])
pdf_path = Path(sys.argv[2])
out_dir = Path(sys.argv[3])
scale = float(sys.argv[4])

sys.path.insert(0, str(pydeps_path))

import pypdfium2 as pdfium

out_dir.mkdir(parents=True, exist_ok=True)
pdf = pdfium.PdfDocument(str(pdf_path))

for index, page in enumerate(pdf, start=1):
    bitmap = page.render(scale=scale)
    image = bitmap.to_pil()
    image.save(out_dir / f"page-{index:02d}.png")

print(len(pdf))
'@

$pageCountText = $renderPython | & $PythonExe - $PyDepsPath $pdfFullPath $outDirFullPath $Scale
$pageCount = [int]($pageCountText | Select-Object -Last 1)

[pscustomobject]@{
    Docx = $docxFullPath
    Pdf = $pdfFullPath
    PagesDirectory = $outDirFullPath
    PageCount = $pageCount
}
