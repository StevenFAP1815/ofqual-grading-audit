# Convierte docs/ofqual_audit_report.docx a PDF usando Microsoft Word (Windows).
#
# Requisitos: Microsoft Word instalado. Generar antes el .docx con:
#     node scripts/export_report_docx.js
# Uso (desde la raíz del proyecto):
#     powershell -File scripts/export_report_pdf.ps1

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$docx = Join-Path $root "docs\ofqual_audit_report.docx"
$pdf = Join-Path $root "docs\ofqual_audit_report.pdf"
$wdFormatPDF = 17  # Código de formato PDF en Word

$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0  # Sin diálogos: con Word invisible, un diálogo dejaría el script bloqueado
try {
    # Argumentos: ruta, confirmar conversión, solo lectura, añadir a recientes
    $document = $word.Documents.Open($docx, $false, $true, $false)
    $document.SaveAs2($pdf, $wdFormatPDF)
    $document.Close($false)
    Write-Output "PDF exportado a $pdf"
}
finally {
    $word.Quit()  # Cerrar Word siempre, aunque falle la conversión
}
