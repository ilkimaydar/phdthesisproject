# Word helpers for tools/make_conf_paper.py (Windows PowerShell 5.1, Microsoft Word installed).
# Actions:
#   convert  -Src <docx> -Dst <docx>            save a copy as Transitional Open XML (the IEEE template ships as Strict)
#   measure  -Docx <docx> [-Pdf <pdf>]          page count, fill of the last page, optional PDF export; prints one JSON line
# Nothing is written outside the paths given. Word runs hidden and is always closed.
param(
    [Parameter(Mandatory = $true)][ValidateSet('convert', 'measure')][string]$Action,
    [string]$Src, [string]$Dst, [string]$Docx, [string]$Pdf
)
$ErrorActionPreference = 'Stop'
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
    if ($Action -eq 'convert') {
        $doc = $word.Documents.Open($Src, $false, $true)
        $doc.SaveAs2($Dst, 12)
        $doc.Close($false)
        Write-Output ('{"action":"convert","dst":"' + ($Dst -replace '\\', '/') + '"}')
    }
    else {
        $doc = $word.Documents.Open($Docx, $false, $true)
        $doc.Repaginate()
        $pages = $doc.ComputeStatistics(2)
        # last non-empty paragraph = end of the text block (the template ends with an empty one-column paragraph)
        $idx = $doc.Paragraphs.Count
        while ($idx -gt 1 -and $doc.Paragraphs.Item($idx).Range.Text.Trim().Length -eq 0) { $idx-- }
        $r = $doc.Paragraphs.Item($idx).Range
        $r.MoveEnd(1, -1) | Out-Null
        $r.Collapse(0)
        $lastPage = $r.Information(3)
        $y = [double]$r.Information(6)
        $x = [double]$r.Information(5)
        $ps = $doc.PageSetup
        $top = [double]$ps.TopMargin
        $textH = [double]$ps.PageHeight - $top - [double]$ps.BottomMargin
        $mid = [double]$ps.PageWidth / 2
        $frac = [Math]::Round((($y - $top) / $textH), 3)
        $words = $doc.ComputeStatistics(0)
        if ($Pdf) { $doc.ExportAsFixedFormat($Pdf, 17) }
        $doc.Close($false)
        $o = [ordered]@{
            action = 'measure'; pages = $pages; last_page = $lastPage; end_x_pt = [Math]::Round($x, 1); end_y_pt = [Math]::Round($y, 1)
            ends_in_right_column = ($x -gt $mid); balanced_fill_fraction = $frac
            length_pages = [Math]::Round(($lastPage - 1) + $frac, 2); words = $words
        }
        Write-Output ($o | ConvertTo-Json -Compress)
    }
}
finally {
    $word.Quit()
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null
}
