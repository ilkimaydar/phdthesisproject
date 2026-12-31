# Render pages of a PDF to PNG with the Windows built-in PDF renderer (Windows PowerShell 5.1; no extra software).
# Usage: powershell -File tools\pdf_to_png.ps1 -Pdf <file.pdf> -OutDir <folder> [-Scale 1.5] [-First 1] [-Last 99]
param([Parameter(Mandatory = $true)][string]$Pdf, [Parameter(Mandatory = $true)][string]$OutDir, [double]$Scale = 1.5, [int]$First = 1, [int]$Last = 99)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$null = [Windows.Storage.StorageFile, Windows.Storage, ContentType = WindowsRuntime]
$null = [Windows.Data.Pdf.PdfDocument, Windows.Data.Pdf, ContentType = WindowsRuntime]
$null = [Windows.Storage.Streams.InMemoryRandomAccessStream, Windows.Storage.Streams, ContentType = WindowsRuntime]
$methods = [System.WindowsRuntimeSystemExtensions].GetMethods()
$asTaskGeneric = ($methods | Where-Object { $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.IsGenericMethod -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' })[0]
$asTaskAction = ($methods | Where-Object { $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and -not $_.IsGenericMethod -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncAction' })[0]
function Await($op, $type) { $t = $asTaskGeneric.MakeGenericMethod($type).Invoke($null, @($op)); $t.Wait(-1) | Out-Null; $t.Result }
function AwaitAction($op) { $t = $asTaskAction.Invoke($null, @($op)); $t.Wait(-1) | Out-Null }
New-Item -ItemType Directory -Force $OutDir | Out-Null
$file = Await ([Windows.Storage.StorageFile]::GetFileFromPathAsync((Resolve-Path $Pdf).Path)) ([Windows.Storage.StorageFile])
$doc = Await ([Windows.Data.Pdf.PdfDocument]::LoadFromFileAsync($file)) ([Windows.Data.Pdf.PdfDocument])
$base = [IO.Path]::GetFileNameWithoutExtension($Pdf)
$count = 0
for ($i = $First - 1; $i -lt [Math]::Min($doc.PageCount, $Last); $i++) {
    $page = $doc.GetPage($i)
    $opts = New-Object Windows.Data.Pdf.PdfPageRenderOptions
    $opts.DestinationWidth = [uint32]($page.Size.Width * $Scale)
    $opts.DestinationHeight = [uint32]($page.Size.Height * $Scale)
    $ms = New-Object Windows.Storage.Streams.InMemoryRandomAccessStream
    AwaitAction ($page.RenderToStreamAsync($ms, $opts))
    $in = [System.IO.WindowsRuntimeStreamExtensions]::AsStreamForRead($ms)
    $outPath = Join-Path $OutDir ('{0}_p{1}.png' -f $base, ($i + 1))
    $fs = [IO.File]::Create($outPath)
    $in.CopyTo($fs)
    $fs.Close(); $in.Close(); $page.Dispose()
    $count++
    Write-Output $outPath
}
Write-Output ("pages rendered: " + $count + " of " + $doc.PageCount)
