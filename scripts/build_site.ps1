# Monta el sitio público (portada + interfaz + informe) en la carpeta _site/.
#
# El repositorio del proyecto es privado; el sitio se publica desde un repositorio
# público aparte (ofqual-audit-site) que SOLO contiene estos archivos.
#
# Uso (desde la raíz del proyecto):
#     powershell -File scripts/build_site.ps1
# Después, para publicar una actualización:
#     cd _site; git add -A; git commit -m "Actualizar sitio"; git push

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$site = Join-Path $root "_site"

# Se conserva la carpeta .git de _site (es el repositorio público); el resto se regenera.
New-Item -ItemType Directory -Force (Join-Path $site "informe") | Out-Null
Copy-Item (Join-Path $root "site\index.html") $site -Force
Copy-Item (Join-Path $root "dashboard") $site -Recurse -Force
Copy-Item (Join-Path $root "docs\ofqual_audit_report.docx") (Join-Path $site "informe") -Force

# El informe se publica solo en Word: el PDF depende de exportarlo con Microsoft Word y puede
# quedar desactualizado. Se borra cualquier PDF de una publicación anterior para no servir
# una versión vieja del informe.
$oldPdf = Join-Path $site "informe\ofqual_audit_report.pdf"
if (Test-Path $oldPdf) {
    Remove-Item $oldPdf
    Write-Output "PDF antiguo eliminado del sitio: el informe se publica solo en Word"
}

# .nojekyll: GitHub Pages sirve los archivos tal cual, sin procesarlos con Jekyll.
New-Item -ItemType File -Force (Join-Path $site ".nojekyll") | Out-Null

@"
# Auditoría ética: algoritmo de notas tipo Ofqual

Sitio público del proyecto final de ética de la inteligencia artificial de Steven Cuellar Justiniano.

- **Portada:** ``index.html``
- **Interfaz interactiva:** ``dashboard/``
- **Informe:** ``informe/`` (Word)

Este repositorio solo contiene los archivos publicados. El código, las pruebas y los datos
del análisis están en un repositorio privado aparte.

Datos: *Student Performance* (Cortez, UCI, CC BY 4.0, doi:10.24432/C5TG7T).
Mecanismo simulado: Ofqual (2020). Simulación con fines académicos; no es una réplica del sistema real.
"@ | Out-File -FilePath (Join-Path $site "README.md") -Encoding utf8

Write-Output "Sitio montado en $site"
