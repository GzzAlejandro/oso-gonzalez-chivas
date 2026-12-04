[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$ErrorActionPreference = 'Stop'

function Find-PowerBiBinDir {
    $candidatos = New-Object System.Collections.Generic.List[string]
    try {
        $appx1 = Get-AppxPackage -Name 'Microsoft.MicrosoftPowerBIDesktop' -ErrorAction SilentlyContinue | Select-Object -First 1 -ExpandProperty InstallLocation
        if ($appx1) { $candidatos.Add((Join-Path $appx1 'bin')) }
    } catch {}
    try {
        $appx2 = Get-AppxPackage -Name '*PowerBIDesktop*' -ErrorAction SilentlyContinue | Select-Object -First 1 -ExpandProperty InstallLocation
        if ($appx2) { $candidatos.Add((Join-Path $appx2 'bin')) }
    } catch {}
    $candidatos.Add('C:\Program Files\Microsoft Power BI Desktop\bin')
    $candidatos.Add('C:\Program Files (x86)\Microsoft Power BI Desktop\bin')

    foreach ($dir in $candidatos) {
        if ($dir -and (Test-Path (Join-Path $dir 'Microsoft.PowerBI.Tabular.dll')) -and (Test-Path (Join-Path $dir 'Microsoft.PowerBI.AdomdClient.dll'))) {
            return $dir
        }
    }
    throw 'No se encontró la carpeta bin de Microsoft Power BI Desktop con Microsoft.PowerBI.Tabular.dll y Microsoft.PowerBI.AdomdClient.dll.'
}

function Find-PowerBiPort {
    $procs = Get-Process -Name 'msmdsrv' -ErrorAction SilentlyContinue
    foreach ($p in $procs) {
        try {
            $conns = Get-NetTCPConnection -OwningProcess $p.Id -State Listen -ErrorAction SilentlyContinue |
                Where-Object { $_.LocalAddress -eq '127.0.0.1' -or $_.LocalAddress -eq '::1' -or $_.LocalAddress -eq '0.0.0.0' } |
                Select-Object -ExpandProperty LocalPort
            foreach ($c in $conns) {
                if ($c -gt 0) { return [int]$c }
            }
        } catch {}
    }

    $patrones = @(
        (Join-Path $env:LOCALAPPDATA 'Microsoft\Power BI Desktop Store App\AnalysisServicesWorkspaces\*\Data\msmdsrv.port.txt'),
        (Join-Path $env:LOCALAPPDATA 'Microsoft\Power BI Desktop\AnalysisServicesWorkspaces\*\Data\msmdsrv.port.txt')
    )
    foreach ($pat in $patrones) {
        $archivos = Get-ChildItem -Path $pat -ErrorAction SilentlyContinue | Sort-Object LastWriteTime -Descending
        foreach ($f in $archivos) {
            $bytes = [System.IO.File]::ReadAllBytes($f.FullName)
            $txt = [System.Text.Encoding]::Unicode.GetString($bytes).Trim([char]0, ' ', "`r", "`n")
            if ($txt -match '^\d+$') {
                return [int]$txt
            }
        }
    }
    throw 'No se detectó ninguna instancia abierta de Power BI Desktop (msmdsrv.exe). Abre primero oso_milito_report.pbip en Power BI Desktop.'
}

$binDir = Find-PowerBiBinDir
Write-Host "Binarios Power BI: $binDir" -ForegroundColor Cyan
[System.Reflection.Assembly]::LoadFrom((Join-Path $binDir 'Microsoft.PowerBI.Tabular.dll')) | Out-Null
[System.Reflection.Assembly]::LoadFrom((Join-Path $binDir 'Microsoft.PowerBI.AdomdClient.dll')) | Out-Null

$port = Find-PowerBiPort
Write-Host "Power BI Desktop conectado en localhost:$port" -ForegroundColor Cyan

$daxDuplasTable = @'
DATATABLE(
    "dupla_alcance_id", STRING,
    "alcance", STRING,
    "club", STRING,
    "es_chivas", INTEGER,
    "jugador_1", STRING,
    "jugador_2", STRING,
    "dupla_nombre", STRING,
    "dupla_corta", STRING,
    "minutos_combinados", INTEGER,
    "indice_ancla_dupla", DOUBLE,
    "pases_precisos_90_dupla", DOUBLE,
    "pases_cmp_pct_dupla", DOUBLE,
    "tkl_plus_int_90_dupla", DOUBLE,
    "acciones_defensivas_90_dupla", DOUBLE,
    "ocasiones_creadas_90_dupla", DOUBLE,
    "ranking_ancla_dupla", INTEGER,
    "ranking_pases_dupla", INTEGER,
    "ranking_tkl_dupla", INTEGER,
    {
        { "Monterrey_Era Milito (Ap25-Ap26)", "Era Milito (Ap25-Ap26)", "Monterrey", 0, "Óliver Torres", "Fidel Ambríz", "Óliver Torres + Fidel Ambríz", "Monterrey (Torres + Ambríz)", 6160, 65.3, 93.8, 88.2, 6.57, 9.2, 2.53, 1, 4, 3 },
        { "Tijuana_Era Milito (Ap25-Ap26)", "Era Milito (Ap25-Ap26)", "Tijuana", 0, "Iván Tona", "Alejandro Gómez", "Iván Tona + Alejandro Gómez", "Tijuana (Tona + Gómez)", 7932, 62.7, 88.2, 85.3, 7.08, 13.94, 1.0, 2, 6, 2 },
        { "Chivas_Era Milito (Ap25-Ap26)", "Era Milito (Ap25-Ap26)", "Chivas", 1, "Fernando ""Oso"" González", "Omar Govea", "Fernando ""Oso"" González + Omar Govea", "Chivas (Oso + Govea)", 6923, 62.5, 106.5, 88.9, 6.22, 9.35, 1.54, 3, 1, 5 },
        { "Toluca_Era Milito (Ap25-Ap26)", "Era Milito (Ap25-Ap26)", "Toluca", 0, "Franco Romero", "Nicolás Castro", "Franco Romero + Nicolás Castro", "Toluca (Romero + Castro)", 7677, 61.0, 98.1, 89.4, 5.03, 6.95, 2.52, 4, 3, 10 },
        { "CF América_Era Milito (Ap25-Ap26)", "Era Milito (Ap25-Ap26)", "CF América", 0, "Érick Sánchez", "Alan Cervantes", "Érick Sánchez + Alan Cervantes", "CF América (Sánchez + Cervantes)", 4449, 60.2, 99.5, 90.3, 5.18, 7.85, 2.19, 5, 2, 9 },
        { "Querétaro FC_Era Milito (Ap25-Ap26)", "Era Milito (Ap25-Ap26)", "Querétaro FC", 0, "Santiago Homenchenko", "Carlo García", "Santiago Homenchenko + Carlo García", "Querétaro FC (Homenchenko + García)", 6075, 59.9, 64.5, 81.6, 8.38, 14.08, 1.82, 6, 15, 1 },
        { "Tigres_Era Milito (Ap25-Ap26)", "Era Milito (Ap25-Ap26)", "Tigres", 0, "Fernando Gorriarán", "César Araújo", "Fernando Gorriarán + César Araújo", "Tigres (Gorriarán + Araújo)", 6007, 58.3, 87.4, 88.2, 6.25, 10.57, 1.83, 7, 7, 4 },
        { "Puebla_Era Milito (Ap25-Ap26)", "Era Milito (Ap25-Ap26)", "Puebla", 0, "Alejandro Organista", "Luis Gabriel Rey", "Alejandro Organista + Luis Gabriel Rey", "Puebla (Organista + Rey)", 5348, 55.2, 78.1, 86.9, 5.83, 10.01, 1.88, 8, 11, 7 },
        { "León_Era Milito (Ap25-Ap26)", "Era Milito (Ap25-Ap26)", "León", 0, "Rodrigo Echeverría", "Fernando Beltrán", "Rodrigo Echeverría + Fernando Beltrán", "León (Echeverría + Beltrán)", 6802, 52.4, 80.8, 86.9, 4.89, 7.9, 2.53, 9, 10, 11 },
        { "Atlético de San Luis_Era Milito (Ap25-Ap26)", "Era Milito (Ap25-Ap26)", "Atlético de San Luis", 0, "Sébastien Salles-Lamonge", "Óscar Macías", "Sébastien Salles-Lamonge + Óscar Macías", "Atlético de San Luis (Salles-Lamonge + Macías)", 7728, 48.9, 86.7, 87.0, 4.27, 6.75, 2.86, 10, 8, 16 },
        { "Cruz Azul_Era Milito (Ap25-Ap26)", "Era Milito (Ap25-Ap26)", "Cruz Azul", 0, "Carlos Rodríguez", "Érik Lira", "Carlos Rodríguez + Érik Lira", "Cruz Azul (Rodríguez + Lira)", 8726, 48.0, 93.4, 87.1, 3.85, 6.46, 3.42, 11, 5, 19 },
        { "Pachuca_Era Milito (Ap25-Ap26)", "Era Milito (Ap25-Ap26)", "Pachuca", 0, "Christian Rivera", "Alán Bautista", "Christian Rivera + Alán Bautista", "Pachuca (Rivera + Bautista)", 6092, 47.2, 69.8, 85.8, 5.87, 8.29, 2.56, 12, 13, 6 },
        { "Pumas_Era Milito (Ap25-Ap26)", "Era Milito (Ap25-Ap26)", "Pumas", 0, "Pedro Vite", "Adalberto Carrasquilla", "Pedro Vite + Adalberto Carrasquilla", "Pumas (Vite + Carrasquilla)", 7748, 45.0, 82.9, 85.1, 4.45, 6.56, 2.91, 13, 9, 15 },
        { "Necaxa_Era Milito (Ap25-Ap26)", "Era Milito (Ap25-Ap26)", "Necaxa", 0, "Danny Leyva", "Lorenzo Faravelli", "Danny Leyva + Lorenzo Faravelli", "Necaxa (Leyva + Faravelli)", 4997, 44.7, 75.9, 84.8, 4.79, 7.28, 3.45, 14, 12, 12 },
        { "Mazatlán FC_Era Milito (Ap25-Ap26)", "Era Milito (Ap25-Ap26)", "Mazatlán FC", 0, "Yoel Bárcenas", "Jordan Sierra", "Yoel Bárcenas + Jordan Sierra", "Mazatlán FC (Bárcenas + Sierra)", 3397, 40.0, 56.4, 82.9, 4.79, 7.8, 2.43, 15, 19, 12 },
        { "Atlas_Era Milito (Ap25-Ap26)", "Era Milito (Ap25-Ap26)", "Atlas", 0, "Aldo Rocha", "Paulo Ramírez", "Aldo Rocha + Paulo Ramírez", "Atlas (Rocha + Ramírez)", 5725, 38.8, 67.8, 83.6, 4.51, 8.54, 1.07, 16, 14, 14 },
        { "Santos Laguna_Era Milito (Ap25-Ap26)", "Era Milito (Ap25-Ap26)", "Santos Laguna", 0, "Aldo López", "Fran Villalba", "Aldo López + Fran Villalba", "Santos Laguna (López + Villalba)", 5105, 38.5, 61.3, 83.7, 4.15, 6.04, 3.16, 17, 16, 17 },
        { "FC Juárez_Era Milito (Ap25-Ap26)", "Era Milito (Ap25-Ap26)", "FC Juárez", 0, "Denzell García", "Guilherme Castilho", "Denzell García + Guilherme Castilho", "FC Juárez (García + Castilho)", 5271, 36.5, 57.8, 81.9, 5.57, 9.0, 2.65, 18, 18, 8 },
        { "Atlante_Era Milito (Ap25-Ap26)", "Era Milito (Ap25-Ap26)", "Atlante", 0, "Eugenio Pizzuto", "Luis Calzadilla", "Eugenio Pizzuto + Luis Calzadilla", "Atlante (Pizzuto + Calzadilla)", 2684, 28.4, 58.2, 82.3, 4.0, 5.6, 2.1, 19, 17, 18 },
        { "Pachuca_Pre-Milito (Ap24-Cl25)", "Pre-Milito (Ap24-Cl25)", "Pachuca", 0, "Elías Montiel", "Pedro Pedraza", "Elías Montiel + Pedro Pedraza", "Pachuca (Montiel + Pedraza)", 4210, 71.2, 85.1, 87.2, 9.22, 12.24, 2.29, 1, 6, 1 },
        { "Toluca_Pre-Milito (Ap24-Cl25)", "Pre-Milito (Ap24-Cl25)", "Toluca", 0, "Marcel Ruíz", "Franco Romero", "Marcel Ruíz + Franco Romero", "Toluca (Ruíz + Romero)", 4715, 65.6, 89.6, 87.6, 8.07, 11.33, 1.51, 2, 4, 3 },
        { "Chivas_Pre-Milito (Ap24-Cl25)", "Pre-Milito (Ap24-Cl25)", "Chivas", 1, "Érick Gutiérrez", "Fernando ""Oso"" González", "Érick Gutiérrez + Fernando ""Oso"" González", "Chivas (Oso + Guti)", 4260, 65.6, 84.5, 85.3, 8.87, 12.35, 1.61, 2, 7, 2 },
        { "León_Pre-Milito (Ap24-Cl25)", "Pre-Milito (Ap24-Cl25)", "León", 0, "Rodrigo Echeverría", "Nicolás Fonseca", "Rodrigo Echeverría + Nicolás Fonseca", "León (Echeverría + Fonseca)", 2799, 64.0, 81.6, 88.1, 6.8, 10.0, 0.9, 4, 8, 6 },
        { "Cruz Azul_Pre-Milito (Ap24-Cl25)", "Pre-Milito (Ap24-Cl25)", "Cruz Azul", 0, "Carlos Rodríguez", "Érik Lira", "Carlos Rodríguez + Érik Lira", "Cruz Azul (Rodríguez + Lira)", 6447, 62.1, 109.0, 88.7, 5.44, 7.88, 3.0, 5, 1, 13 },
        { "Atlético de San Luis_Pre-Milito (Ap24-Cl25)", "Pre-Milito (Ap24-Cl25)", "Atlético de San Luis", 0, "Rodrigo Dourado", "Sébastien Salles-Lamonge", "Rodrigo Dourado + Sébastien Salles-Lamonge", "Atlético de San Luis (Dourado + Salles-Lamonge)", 6060, 58.2, 85.6, 86.8, 5.71, 8.96, 2.46, 6, 5, 11 },
        { "Monterrey_Pre-Milito (Ap24-Cl25)", "Pre-Milito (Ap24-Cl25)", "Monterrey", 0, "Jorge Rodríguez", "Óliver Torres", "Jorge Rodríguez + Óliver Torres", "Monterrey (Rodríguez + Torres)", 5470, 58.1, 96.2, 84.7, 6.92, 10.41, 2.71, 7, 3, 5 },
        { "Santos Laguna_Pre-Milito (Ap24-Cl25)", "Pre-Milito (Ap24-Cl25)", "Santos Laguna", 0, "Aldo López", "Javier Güémez", "Aldo López + Javier Güémez", "Santos Laguna (López + Güémez)", 3400, 56.5, 72.2, 86.7, 6.51, 10.2, 1.95, 8, 13, 7 },
        { "CF América_Pre-Milito (Ap24-Cl25)", "Pre-Milito (Ap24-Cl25)", "CF América", 0, "Álvaro Fidalgo", "Erick Sánchez", "Álvaro Fidalgo + Erick Sánchez", "CF América (Fidalgo + Sánchez)", 5849, 55.9, 100.4, 88.8, 4.47, 6.71, 3.51, 9, 2, 16 },
        { "Necaxa_Pre-Milito (Ap24-Cl25)", "Pre-Milito (Ap24-Cl25)", "Necaxa", 0, "Agustín Palavecino", "Iván Rodríguez", "Agustín Palavecino + Iván Rodríguez", "Necaxa (Palavecino + Rodríguez)", 4538, 54.8, 75.5, 83.6, 7.4, 11.42, 3.44, 10, 12, 4 },
        { "Atlas_Pre-Milito (Ap24-Cl25)", "Pre-Milito (Ap24-Cl25)", "Atlas", 0, "Aldo Rocha", "Jeremy Márquez", "Aldo Rocha + Jeremy Márquez", "Atlas (Rocha + Márquez)", 5094, 52.8, 81.5, 84.9, 6.43, 8.67, 2.25, 11, 9, 8 },
        { "Pumas_Pre-Milito (Ap24-Cl25)", "Pre-Milito (Ap24-Cl25)", "Pumas", 0, "José Caicedo", "César Huerta", "José Caicedo + César Huerta", "Pumas (Caicedo + Huerta)", 4530, 41.5, 70.1, 83.2, 5.5, 7.7, 3.25, 12, 14, 12 },
        { "Mazatlán FC_Pre-Milito (Ap24-Cl25)", "Pre-Milito (Ap24-Cl25)", "Mazatlán FC", 0, "Jordan Sierra", "Yoel Bárcenas", "Jordan Sierra + Yoel Bárcenas", "Mazatlán FC (Sierra + Bárcenas)", 3353, 40.9, 69.1, 83.3, 4.96, 6.91, 3.03, 13, 15, 15 },
        { "Tijuana_Pre-Milito (Ap24-Cl25)", "Pre-Milito (Ap24-Cl25)", "Tijuana", 0, "Efraín Álvarez", "Alejandro Gómez", "Efraín Álvarez + Alejandro Gómez", "Tijuana (Álvarez + Gómez)", 4620, 40.6, 75.6, 81.1, 4.98, 8.53, 3.09, 14, 11, 14 },
        { "Tigres_Pre-Milito (Ap24-Cl25)", "Pre-Milito (Ap24-Cl25)", "Tigres", 0, "Fernando Gorriarán", "Juan Brunetta", "Fernando Gorriarán + Juan Brunetta", "Tigres (Gorriarán + Brunetta)", 5865, 40.5, 80.6, 84.3, 4.07, 5.44, 3.81, 15, 10, 18 },
        { "Querétaro FC_Pre-Milito (Ap24-Cl25)", "Pre-Milito (Ap24-Cl25)", "Querétaro FC", 0, "Federico Lértora", "Kevin Escamilla", "Federico Lértora + Kevin Escamilla", "Querétaro FC (Lértora + Escamilla)", 4317, 40.5, 56.7, 81.3, 6.29, 12.23, 1.38, 15, 17, 10 },
        { "Puebla_Pre-Milito (Ap24-Cl25)", "Pre-Milito (Ap24-Cl25)", "Puebla", 0, "Brayan Angulo", "Pablo González", "Brayan Angulo + Pablo González", "Puebla (Angulo + González)", 4427, 39.8, 54.1, 79.8, 6.31, 10.5, 1.43, 17, 18, 9 },
        { "FC Juárez_Pre-Milito (Ap24-Cl25)", "Pre-Milito (Ap24-Cl25)", "FC Juárez", 0, "Guilherme Castilho", "Diéter Villalpando", "Guilherme Castilho + Diéter Villalpando", "FC Juárez (Castilho + Villalpando)", 4133, 29.3, 61.0, 80.2, 4.34, 6.4, 3.16, 18, 16, 17 },
        { "Toluca_Global (Ap24-Ap26)", "Global (Ap24-Ap26)", "Toluca", 0, "Marcel Ruíz", "Franco Romero", "Marcel Ruíz + Franco Romero", "Toluca (Ruíz + Romero)", 11608, 68.4, 98.4, 88.3, 7.35, 10.36, 1.88, 1, 4, 2 },
        { "Monterrey_Global (Ap24-Ap26)", "Global (Ap24-Ap26)", "Monterrey", 0, "Óliver Torres", "Jorge Rodríguez", "Óliver Torres + Jorge Rodríguez", "Monterrey (Torres + Rodríguez)", 10461, 64.8, 96.6, 86.1, 7.1, 10.57, 2.73, 2, 5, 4 },
        { "Chivas_Global (Ap24-Ap26)", "Global (Ap24-Ap26)", "Chivas", 1, "Fernando ""Oso"" González", "Omar Govea", "Fernando ""Oso"" González + Omar Govea", "Chivas (Oso + Govea)", 8972, 63.4, 104.1, 88.4, 6.44, 9.58, 1.43, 3, 1, 7 },
        { "Querétaro FC_Global (Ap24-Ap26)", "Global (Ap24-Ap26)", "Querétaro FC", 0, "Santiago Homenchenko", "Carlo García", "Santiago Homenchenko + Carlo García", "Querétaro FC (Homenchenko + García)", 6075, 59.9, 64.5, 81.6, 8.38, 14.08, 1.82, 4, 15, 1 },
        { "Tijuana_Global (Ap24-Ap26)", "Global (Ap24-Ap26)", "Tijuana", 0, "Iván Tona", "Alejandro Gómez", "Iván Tona + Alejandro Gómez", "Tijuana (Tona + Gómez)", 12135, 59.0, 91.9, 84.7, 6.66, 12.66, 1.3, 5, 6, 6 },
        { "CF América_Global (Ap24-Ap26)", "Global (Ap24-Ap26)", "CF América", 0, "Érick Sánchez", "Álvaro Fidalgo", "Érick Sánchez + Álvaro Fidalgo", "CF América (Sánchez + Fidalgo)", 10264, 56.2, 103.6, 88.9, 4.49, 6.78, 3.19, 6, 2, 17 },
        { "Necaxa_Global (Ap24-Ap26)", "Global (Ap24-Ap26)", "Necaxa", 0, "Agustín Palavecino", "Iván Rodríguez", "Agustín Palavecino + Iván Rodríguez", "Necaxa (Palavecino + Rodríguez)", 7231, 56.0, 76.9, 83.0, 7.21, 10.76, 3.68, 7, 11, 3 },
        { "Cruz Azul_Global (Ap24-Ap26)", "Global (Ap24-Ap26)", "Cruz Azul", 0, "Carlos Rodríguez", "Érik Lira", "Carlos Rodríguez + Érik Lira", "Cruz Azul (Rodríguez + Lira)", 15173, 54.0, 100.1, 87.8, 4.53, 7.07, 3.24, 8, 3, 15 },
        { "León_Global (Ap24-Ap26)", "Global (Ap24-Ap26)", "León", 0, "Rodrigo Echeverría", "Fernando Beltrán", "Rodrigo Echeverría + Fernando Beltrán", "León (Echeverría + Beltrán)", 8232, 53.7, 80.8, 87.0, 5.04, 7.98, 2.53, 9, 10, 12 },
        { "Atlas_Global (Ap24-Ap26)", "Global (Ap24-Ap26)", "Atlas", 0, "Aldo Rocha", "Víctor Ríos", "Aldo Rocha + Víctor Ríos", "Atlas (Rocha + Ríos)", 9245, 50.9, 72.2, 84.6, 7.02, 12.7, 1.08, 10, 13, 5 },
        { "Atlético de San Luis_Global (Ap24-Ap26)", "Global (Ap24-Ap26)", "Atlético de San Luis", 0, "Sébastien Salles-Lamonge", "Óscar Macías", "Sébastien Salles-Lamonge + Óscar Macías", "Atlético de San Luis (Salles-Lamonge + Macías)", 13033, 50.4, 87.5, 86.9, 4.51, 6.55, 2.62, 11, 7, 16 },
        { "Pachuca_Global (Ap24-Ap26)", "Global (Ap24-Ap26)", "Pachuca", 0, "Alán Bautista", "Elías Montiel", "Alán Bautista + Elías Montiel", "Pachuca (Bautista + Montiel)", 6822, 50.2, 74.9, 84.6, 6.02, 7.83, 3.44, 12, 12, 9 },
        { "Santos Laguna_Global (Ap24-Ap26)", "Global (Ap24-Ap26)", "Santos Laguna", 0, "Aldo López", "Javier Güémez", "Aldo López + Javier Güémez", "Santos Laguna (López + Güémez)", 7375, 48.7, 63.5, 85.7, 5.69, 9.05, 1.42, 13, 16, 10 },
        { "Puebla_Global (Ap24-Ap26)", "Global (Ap24-Ap26)", "Puebla", 0, "Alejandro Organista", "Brayan Angulo", "Alejandro Organista + Brayan Angulo", "Puebla (Organista + Angulo)", 6216, 48.3, 67.2, 83.3, 6.26, 9.63, 2.33, 14, 14, 8 },
        { "Pumas_Global (Ap24-Ap26)", "Global (Ap24-Ap26)", "Pumas", 0, "Adalberto Carrasquilla", "José Caicedo", "Adalberto Carrasquilla + José Caicedo", "Pumas (Carrasquilla + Caicedo)", 8951, 44.6, 83.9, 83.9, 4.85, 7.85, 2.25, 15, 8, 13 },
        { "Tigres_Global (Ap24-Ap26)", "Global (Ap24-Ap26)", "Tigres", 0, "Fernando Gorriarán", "Juan Brunetta", "Fernando Gorriarán + Juan Brunetta", "Tigres (Gorriarán + Brunetta)", 11763, 43.1, 82.6, 84.9, 4.35, 6.44, 3.72, 16, 9, 18 },
        { "Mazatlán FC_Global (Ap24-Ap26)", "Global (Ap24-Ap26)", "Mazatlán FC", 0, "Yoel Bárcenas", "Jordan Sierra", "Yoel Bárcenas + Jordan Sierra", "Mazatlán FC (Bárcenas + Sierra)", 6750, 40.5, 63.4, 83.4, 4.79, 7.29, 2.61, 17, 17, 14 },
        { "FC Juárez_Global (Ap24-Ap26)", "Global (Ap24-Ap26)", "FC Juárez", 0, "Guilherme Castilho", "Denzell García", "Guilherme Castilho + Denzell García", "FC Juárez (Castilho + García)", 7452, 35.4, 57.4, 81.5, 5.39, 8.76, 2.74, 18, 19, 11 },
        { "Atlante_Global (Ap24-Ap26)", "Global (Ap24-Ap26)", "Atlante", 0, "Eugenio Pizzuto", "Luis Calzadilla", "Eugenio Pizzuto + Luis Calzadilla", "Atlante (Pizzuto + Calzadilla)", 2684, 28.4, 58.2, 82.3, 4.0, 5.6, 2.1, 19, 18, 19 }
    }
)
'@

$columnasCalculadas = @(
    @{
        Table = 'fact_chivas_tiros_espacial'
        Name = 'estado_oso_tiro'
        Expression = @'
IF(fact_chivas_tiros_espacial[oso_en_cancha_flag] = 1, "Con Oso ON", "Sin Oso OFF")
'@
    },
    @{
        Table = 'fact_chivas_tiros_espacial'
        Name = 'zona_tiro_etiqueta'
        Expression = @'
IF(fact_chivas_tiros_espacial[es_zona_14] = 1, "Zona 14 (Frontal)", IF(fact_chivas_tiros_espacial[dentro_area] = 1, "Dentro del Área", "Exterior / Otras"))
'@
    }
)

$medidas = @(
    @{
        Name = @'
Minutos Jugados (Logs Chivas)
'@
        Expression = @'
SUM(fact_chivas_mediocentros_logs[minutos])
'@
        FormatString = @'
#,##0
'@
        DisplayFolder = @'
02. Doble Pivote y Sinergias
'@
        Description = @'
Minutos totales disputados por cada mediocampista en Liga MX.
'@
    },
    @{
        Name = @'
Acciones Defensivas / 90 (Logs Chivas)
'@
        Expression = @'
DIVIDE(SUM(fact_chivas_mediocentros_logs[acciones_defensivas]) * 90, SUM(fact_chivas_mediocentros_logs[minutos]), BLANK())
'@
        FormatString = @'
0.00
'@
        DisplayFolder = @'
02. Doble Pivote y Sinergias
'@
        Description = @'
Acciones defensivas totales por 90 minutos entre mediocentros de Chivas.
'@
    },
    @{
        Name = @'
Pases Último Tercio / 90 (Logs Chivas)
'@
        Expression = @'
DIVIDE(SUM(fact_chivas_mediocentros_logs[pases_ultimo_tercio]) * 90, SUM(fact_chivas_mediocentros_logs[minutos]), BLANK())
'@
        FormatString = @'
0.00
'@
        DisplayFolder = @'
02. Doble Pivote y Sinergias
'@
        Description = @'
Pases progresivos al último tercio por 90 minutos entre mediocentros de Chivas.
'@
    },
    @{
        Name = @'
Ocasiones Creadas / 90 (Logs Chivas)
'@
        Expression = @'
DIVIDE(SUM(fact_chivas_mediocentros_logs[ocasiones_creadas]) * 90, SUM(fact_chivas_mediocentros_logs[minutos]), BLANK())
'@
        FormatString = @'
0.00
'@
        DisplayFolder = @'
02. Doble Pivote y Sinergias
'@
        Description = @'
Ocasiones de gol generadas por 90 minutos entre mediocentros de Chivas.
'@
    },
    @{
        Name = @'
Rating Promedio (Logs Chivas)
'@
        Expression = @'
AVERAGEX(FILTER(fact_chivas_mediocentros_logs, NOT(ISBLANK(fact_chivas_mediocentros_logs[rating]))), fact_chivas_mediocentros_logs[rating])
'@
        FormatString = @'
0.00
'@
        DisplayFolder = @'
02. Doble Pivote y Sinergias
'@
        Description = @'
Calificación FotMob promedio ponderada por partido para mediocentros de Chivas.
'@
    },
    @{
        Name = @'
Color Barra Pareja Mediocampo
'@
        Expression = @'
SWITCH(SELECTEDVALUE(fact_chivas_partidos[pareja_mediocampo]), "Oso + Omar Govea", "#C8102E", "Sin Oso Titular", "#94A3B8", "#00205B")
'@
        FormatString = ''
        DisplayFolder = @'
02. Doble Pivote y Sinergias
'@
        Description = @'
Regla hexadecimal para formato condicional fx destacando la dupla Oso + Omar Govea.
'@
    },
    @{
        Name = @'
Color Punto Mediocentro Chivas
'@
        Expression = @'
SWITCH(SELECTEDVALUE(fact_chivas_mediocentros_logs[jugador]), "Fernando ""Oso"" González", "#C8102E", "Omar Govea", "#00205B", "Luis Romo", "#D97706", "#64748B")
'@
        FormatString = ''
        DisplayFolder = @'
02. Doble Pivote y Sinergias
'@
        Description = @'
Regla hexadecimal para formato condicional fx en el cuadrante Intra-Chivas.
'@
    },
    @{
        Name = @'
Dupla LMX · Índice Ancla
'@
        Expression = @'
VAR EraVal = IF(HASONEVALUE(fact_chivas_partidos[era_dt]), SELECTEDVALUE(fact_chivas_partidos[era_dt]), "Global")
VAR AlcObjetivo = SWITCH(EraVal, "Era Milito", "Era Milito (Ap25-Ap26)", "Pre-Milito", "Pre-Milito (Ap24-Cl25)", "Global (Ap24-Ap26)")
RETURN
CALCULATE(AVERAGE(agg_ligamx_duplas_mediocentros[indice_ancla_dupla]), agg_ligamx_duplas_mediocentros[alcance] = AlcObjetivo)
'@
        FormatString = @'
0.0
'@
        DisplayFolder = @'
02. Doble Pivote y Sinergias
'@
        Description = @'
Índice Ancla combinado del doble pivote titular por club en Liga MX, filtrado por la era seleccionada.
'@
    },
    @{
        Name = @'
Dupla LMX · Pases Precisos / 90
'@
        Expression = @'
VAR EraVal = IF(HASONEVALUE(fact_chivas_partidos[era_dt]), SELECTEDVALUE(fact_chivas_partidos[era_dt]), "Global")
VAR AlcObjetivo = SWITCH(EraVal, "Era Milito", "Era Milito (Ap25-Ap26)", "Pre-Milito", "Pre-Milito (Ap24-Cl25)", "Global (Ap24-Ap26)")
RETURN
CALCULATE(AVERAGE(agg_ligamx_duplas_mediocentros[pases_precisos_90_dupla]), agg_ligamx_duplas_mediocentros[alcance] = AlcObjetivo)
'@
        FormatString = @'
0.0
'@
        DisplayFolder = @'
02. Doble Pivote y Sinergias
'@
        Description = @'
Pases precisos por 90 min combinados de los dos pivotes principales de cada club de Liga MX.
'@
    },
    @{
        Name = @'
Dupla LMX · Tkl + Int / 90
'@
        Expression = @'
VAR EraVal = IF(HASONEVALUE(fact_chivas_partidos[era_dt]), SELECTEDVALUE(fact_chivas_partidos[era_dt]), "Global")
VAR AlcObjetivo = SWITCH(EraVal, "Era Milito", "Era Milito (Ap25-Ap26)", "Pre-Milito", "Pre-Milito (Ap24-Cl25)", "Global (Ap24-Ap26)")
RETURN
CALCULATE(AVERAGE(agg_ligamx_duplas_mediocentros[tkl_plus_int_90_dupla]), agg_ligamx_duplas_mediocentros[alcance] = AlcObjetivo)
'@
        FormatString = @'
0.00
'@
        DisplayFolder = @'
02. Doble Pivote y Sinergias
'@
        Description = @'
Entradas más intercepciones por 90 min combinadas del doble pivote por club en Liga MX.
'@
    },
    @{
        Name = @'
Dupla LMX · % Precisión Pase
'@
        Expression = @'
VAR EraVal = IF(HASONEVALUE(fact_chivas_partidos[era_dt]), SELECTEDVALUE(fact_chivas_partidos[era_dt]), "Global")
VAR AlcObjetivo = SWITCH(EraVal, "Era Milito", "Era Milito (Ap25-Ap26)", "Pre-Milito", "Pre-Milito (Ap24-Cl25)", "Global (Ap24-Ap26)")
RETURN
DIVIDE(CALCULATE(AVERAGE(agg_ligamx_duplas_mediocentros[pases_cmp_pct_dupla]), agg_ligamx_duplas_mediocentros[alcance] = AlcObjetivo), 100, BLANK())
'@
        FormatString = @'
0.0%
'@
        DisplayFolder = @'
02. Doble Pivote y Sinergias
'@
        Description = @'
Precisión promedio de pase de la dupla titular de cada club en Liga MX.
'@
    },
    @{
        Name = @'
Dupla LMX · Minutos Combinados
'@
        Expression = @'
VAR EraVal = IF(HASONEVALUE(fact_chivas_partidos[era_dt]), SELECTEDVALUE(fact_chivas_partidos[era_dt]), "Global")
VAR AlcObjetivo = SWITCH(EraVal, "Era Milito", "Era Milito (Ap25-Ap26)", "Pre-Milito", "Pre-Milito (Ap24-Cl25)", "Global (Ap24-Ap26)")
RETURN
CALCULATE(SUM(agg_ligamx_duplas_mediocentros[minutos_combinados]), agg_ligamx_duplas_mediocentros[alcance] = AlcObjetivo)
'@
        FormatString = @'
#,##0
'@
        DisplayFolder = @'
02. Doble Pivote y Sinergias
'@
        Description = @'
Minutos totales sumados entre los dos pivotes principales de cada club en el alcance.
'@
    },
    @{
        Name = @'
Dupla LMX · Integrantes
'@
        Expression = @'
VAR EraVal = IF(HASONEVALUE(fact_chivas_partidos[era_dt]), SELECTEDVALUE(fact_chivas_partidos[era_dt]), "Global")
VAR AlcObjetivo = SWITCH(EraVal, "Era Milito", "Era Milito (Ap25-Ap26)", "Pre-Milito", "Pre-Milito (Ap24-Cl25)", "Global (Ap24-Ap26)")
RETURN
CALCULATE(SELECTEDVALUE(agg_ligamx_duplas_mediocentros[dupla_nombre]), agg_ligamx_duplas_mediocentros[alcance] = AlcObjetivo)
'@
        FormatString = ''
        DisplayFolder = @'
02. Doble Pivote y Sinergias
'@
        Description = @'
Nombres completos de los dos pivotes titulares de cada club según la era seleccionada (para Tooltips).
'@
    },
    @{
        Name = @'
Dupla LMX · Ranking Ancla
'@
        Expression = @'
VAR EraVal = IF(HASONEVALUE(fact_chivas_partidos[era_dt]), SELECTEDVALUE(fact_chivas_partidos[era_dt]), "Global")
VAR AlcObjetivo = SWITCH(EraVal, "Era Milito", "Era Milito (Ap25-Ap26)", "Pre-Milito", "Pre-Milito (Ap24-Cl25)", "Global (Ap24-Ap26)")
RETURN
CALCULATE(MIN(agg_ligamx_duplas_mediocentros[ranking_ancla_dupla]), agg_ligamx_duplas_mediocentros[alcance] = AlcObjetivo)
'@
        FormatString = @'
#0
'@
        DisplayFolder = @'
02. Doble Pivote y Sinergias
'@
        Description = @'
Posición del doble pivote en el Ranking Índice Ancla de Liga MX según la era seleccionada (para Tooltips).
'@
    },
    @{
        Name = @'
Color Dupla Liga MX
'@
        Expression = @'
VAR ClubSel = SELECTEDVALUE(agg_ligamx_duplas_mediocentros[club])
RETURN
IF(
    MAX(agg_ligamx_duplas_mediocentros[es_chivas]) = 1,
    "#C8102E",
    IF(ClubSel IN { "Toluca", "Monterrey", "CF América", "Cruz Azul", "Tigres" }, "#00205B", "#CBD5E1")
)
'@
        FormatString = ''
        DisplayFolder = @'
02. Doble Pivote y Sinergias
'@
        Description = @'
Jerarquía de color hexadecimal: Chivas en Rojo (#C8102E), rivales Top en Azul Marino (#00205B) y resto de la liga en Gris Pizarra (#CBD5E1).
'@
    },
    @{
        Name = @'
Tiros Zona 14 / 90 (Con Oso ON)
'@
        Expression = @'
VAR MinOn = SUMX(FILTER(fact_chivas_partidos, NOT(ISBLANK(fact_chivas_partidos[xg_favor]))), MIN(fact_chivas_partidos[oso_minutos], 90)) VAR TirosZ14On = CALCULATE([Tiros Concedidos en Zona 14], fact_chivas_tiros_espacial[oso_en_cancha_flag] = 1) RETURN DIVIDE(TirosZ14On * 90, MinOn, BLANK())
'@
        FormatString = @'
0.00
'@
        DisplayFolder = @'
04. Blindaje Espacial y Zona 14
'@
        Description = @'
Tasa de tiros concedidos desde Zona 14 por cada 90 minutos reales del Oso en cancha (partidos con shotmap).
'@
    },
    @{
        Name = @'
Tiros Zona 14 / 90 (Sin Oso OFF)
'@
        Expression = @'
VAR MinOff = SUMX(FILTER(fact_chivas_partidos, NOT(ISBLANK(fact_chivas_partidos[xg_favor]))), 90 - MIN(fact_chivas_partidos[oso_minutos], 90)) VAR TirosZ14Off = CALCULATE([Tiros Concedidos en Zona 14], fact_chivas_tiros_espacial[oso_en_cancha_flag] = 0) RETURN DIVIDE(TirosZ14Off * 90, MinOff, BLANK())
'@
        FormatString = @'
0.00
'@
        DisplayFolder = @'
04. Blindaje Espacial y Zona 14
'@
        Description = @'
Tasa de tiros concedidos desde Zona 14 por cada 90 minutos sin el Oso en cancha (partidos con shotmap).
'@
    },
    @{
        Name = @'
% Reducción Tiros Zona 14 (ON vs OFF)
'@
        Expression = @'
VAR OnRate = [Tiros Zona 14 / 90 (Con Oso ON)] VAR OffRate = [Tiros Zona 14 / 90 (Sin Oso OFF)] RETURN DIVIDE(OnRate - OffRate, OffRate, BLANK())
'@
        FormatString = @'
+0.0%;-0.0%;0.0%
'@
        DisplayFolder = @'
04. Blindaje Espacial y Zona 14
'@
        Description = @'
Variación porcentual en volumen de disparos concedidos en Zona 14 con el Oso ON vs OFF.
'@
    },
    @{
        Name = @'
xGA / 90 (Con Oso ON)
'@
        Expression = @'
VAR MinOn = SUMX(FILTER(fact_chivas_partidos, NOT(ISBLANK(fact_chivas_partidos[xg_favor]))), MIN(fact_chivas_partidos[oso_minutos], 90)) VAR XgaOn = CALCULATE(SUM(fact_chivas_tiros_espacial[xg]), fact_chivas_tiros_espacial[tipo_tiro] = "Concedido (Rival)", fact_chivas_tiros_espacial[oso_en_cancha_flag] = 1) RETURN DIVIDE(XgaOn * 90, MinOn, BLANK())
'@
        FormatString = @'
0.00
'@
        DisplayFolder = @'
04. Blindaje Espacial y Zona 14
'@
        Description = @'
Goles esperados concedidos (xGA) por cada 90 minutos reales con el Oso en cancha.
'@
    },
    @{
        Name = @'
xGA / 90 (Sin Oso OFF)
'@
        Expression = @'
VAR MinOff = SUMX(FILTER(fact_chivas_partidos, NOT(ISBLANK(fact_chivas_partidos[xg_favor]))), 90 - MIN(fact_chivas_partidos[oso_minutos], 90)) VAR XgaOff = CALCULATE(SUM(fact_chivas_tiros_espacial[xg]), fact_chivas_tiros_espacial[tipo_tiro] = "Concedido (Rival)", fact_chivas_tiros_espacial[oso_en_cancha_flag] = 0) RETURN DIVIDE(XgaOff * 90, MinOff, BLANK())
'@
        FormatString = @'
0.00
'@
        DisplayFolder = @'
04. Blindaje Espacial y Zona 14
'@
        Description = @'
Goles esperados concedidos (xGA) por cada 90 minutos reales sin el Oso en cancha.
'@
    },
    @{
        Name = @'
Tiros Concedidos / 90 (Con Oso ON)
'@
        Expression = @'
VAR MinOn = SUMX(FILTER(fact_chivas_partidos, NOT(ISBLANK(fact_chivas_partidos[xg_favor]))), MIN(fact_chivas_partidos[oso_minutos], 90)) VAR TirosOn = CALCULATE(COUNTROWS(fact_chivas_tiros_espacial), fact_chivas_tiros_espacial[tipo_tiro] = "Concedido (Rival)", fact_chivas_tiros_espacial[oso_en_cancha_flag] = 1) RETURN DIVIDE(TirosOn * 90, MinOn, BLANK())
'@
        FormatString = @'
0.00
'@
        DisplayFolder = @'
04. Blindaje Espacial y Zona 14
'@
        Description = @'
Total de disparos rivales concedidos por cada 90 minutos reales con el Oso en cancha.
'@
    },
    @{
        Name = @'
Tiros Concedidos / 90 (Sin Oso OFF)
'@
        Expression = @'
VAR MinOff = SUMX(FILTER(fact_chivas_partidos, NOT(ISBLANK(fact_chivas_partidos[xg_favor]))), 90 - MIN(fact_chivas_partidos[oso_minutos], 90)) VAR TirosOff = CALCULATE(COUNTROWS(fact_chivas_tiros_espacial), fact_chivas_tiros_espacial[tipo_tiro] = "Concedido (Rival)", fact_chivas_tiros_espacial[oso_en_cancha_flag] = 0) RETURN DIVIDE(TirosOff * 90, MinOff, BLANK())
'@
        FormatString = @'
0.00
'@
        DisplayFolder = @'
04. Blindaje Espacial y Zona 14
'@
        Description = @'
Total de disparos rivales concedidos por cada 90 minutos reales sin el Oso en cancha.
'@
    },
    @{
        Name = @'
Centroide X Mediocentro (m)
'@
        Expression = @'
AVERAGE(fact_mediocentros_heatmap_coords[x])
'@
        FormatString = @'
0.0
'@
        DisplayFolder = @'
04. Blindaje Espacial y Zona 14
'@
        Description = @'
Posición longitudinal promedio (0-105m) de cada mediocampista para graficar escalonamiento en cancha.
'@
    },
    @{
        Name = @'
Centroide Y Mediocentro (m)
'@
        Expression = @'
AVERAGE(fact_mediocentros_heatmap_coords[y])
'@
        FormatString = @'
0.0
'@
        DisplayFolder = @'
04. Blindaje Espacial y Zona 14
'@
        Description = @'
Posición transversal promedio (0-68m) de cada mediocampista para graficar amplitud en cancha.
'@
    },
    @{
        Name = @'
Toques Mediocentro (Mapa)
'@
        Expression = @'
COUNTROWS(fact_mediocentros_heatmap_coords)
'@
        FormatString = @'
#,##0
'@
        DisplayFolder = @'
04. Blindaje Espacial y Zona 14
'@
        Description = @'
Volumen total de toques con balón para dimensionar el tamaño del punto en el mapa posicional.
'@
    },
    @{
        Name = @'
Color Mediocentro Mapa
'@
        Expression = @'
SWITCH(SELECTEDVALUE(fact_mediocentros_heatmap_coords[jugador]), "Fernando ""Oso"" González", "#C8102E", "Omar Govea", "#00205B", "Luis Romo", "#D97706", "#64748B")
'@
        FormatString = ''
        DisplayFolder = @'
04. Blindaje Espacial y Zona 14
'@
        Description = @'
Regla hexadecimal para distinguir al Oso (Rojo), Govea (Azul) y Romo (Amarillo) sobre la cancha.
'@
    },
    @{
        Name = @'
P2 Subtitulo Colectivo
'@
        Expression = @'
VAR EraTxt = IF(HASONEVALUE(fact_chivas_partidos[era_dt]), SELECTEDVALUE(fact_chivas_partidos[era_dt]), "Global (Ap24–Ap26)")
VAR PjTot = COALESCE([Partidos Jugados], 0)
VAR PjTit = COALESCE(CALCULATE(COUNTROWS(fact_chivas_partidos), fact_chivas_partidos[oso_estatus] = "Titular"), 0)
RETURN
EraTxt & " · Liga MX" & UNICHAR(10) & PjTot & " PJ (" & PjTit & " con Oso titular)"
'@
        FormatString = ''
        DisplayFolder = @'
08. Ficha Colectiva Panel 2
'@
        Description = @'
Encabezado dinámico de la barra lateral del Panel 2 con era y muestra de partidos.
'@
    },
    @{
        Name = @'
P2 Bloque Impacto OnOff
'@
        Expression = @'
VAR Nl = UNICHAR(10)
VAR PjTit = COALESCE(CALCULATE(COUNTROWS(fact_chivas_partidos), fact_chivas_partidos[oso_estatus] = "Titular"), 0)
VAR PjAus = COALESCE(CALCULATE(COUNTROWS(fact_chivas_partidos), fact_chivas_partidos[oso_estatus] = "Ausente"), 0)
VAR PjSup = COALESCE(CALCULATE(COUNTROWS(fact_chivas_partidos), fact_chivas_partidos[oso_estatus] = "Suplente"), 0)
VAR PppTit = [PPP con Oso Titular]
VAR PppAus = [PPP Sin Oso (Ausente)]
VAR PppSup = CALCULATE([Puntos por Partido (PPP)], fact_chivas_partidos[oso_estatus] = "Suplente")
VAR DiffPpp = PppTit - PppAus
VAR CsTit = CALCULATE([% Porterías a Cero], fact_chivas_partidos[oso_estatus] = "Titular")
VAR CsAus = CALCULATE([% Porterías a Cero], fact_chivas_partidos[oso_estatus] = "Ausente")
RETURN
"• Titular (" & PjTit & " PJ): " & FORMAT(PppTit, "0.00") & " PPP · " & FORMAT(CsTit, "0.0%") & " CS" & Nl &
"• Ausente (" & PjAus & " PJ): " & FORMAT(PppAus, "0.00") & " PPP · " & FORMAT(CsAus, "0.0%") & " CS" & Nl &
"• Diferencial Neto: " & FORMAT(DiffPpp, "+0.00;-0.00;0.00") & " PPP" & Nl &
"• Suplente (" & PjSup & " PJ): " & FORMAT(PppSup, "0.00") & " PPP (cierre)"
'@
        FormatString = ''
        DisplayFolder = @'
08. Ficha Colectiva Panel 2
'@
        Description = @'
Bloque dinámico On/Off colectivo de Chivas (4 líneas compactas alineadas al formato del Panel 1).
'@
    },
    @{
        Name = @'
P2 Bloque Doble Pivote
'@
        Expression = @'
VAR Nl = UNICHAR(10)
VAR EraVal = IF(HASONEVALUE(fact_chivas_partidos[era_dt]), SELECTEDVALUE(fact_chivas_partidos[era_dt]), "Global")
VAR ParejaTop = IF(EraVal = "Pre-Milito", "Oso + Érick Gutiérrez", "Oso + Omar Govea")
VAR ParejaCorta = IF(EraVal = "Pre-Milito", "Oso + Guti", "Oso + Govea")
VAR SocioNom = IF(EraVal = "Pre-Milito", "Érick Gutiérrez", "Omar Govea")
VAR SocioCorto = IF(EraVal = "Pre-Milito", "Guti", "Govea")
VAR PjPar = COALESCE(CALCULATE(COUNTROWS(fact_chivas_partidos), fact_chivas_partidos[pareja_mediocampo] = ParejaTop), 0)
VAR PppPar = CALCULATE([Puntos por Partido (PPP)], fact_chivas_partidos[pareja_mediocampo] = ParejaTop)
VAR OsoDef = CALCULATE([Acciones Defensivas / 90 (Logs Chivas)], fact_chivas_mediocentros_logs[jugador] = "Fernando ""Oso"" González")
VAR SocioDef = CALCULATE([Acciones Defensivas / 90 (Logs Chivas)], fact_chivas_mediocentros_logs[jugador] = SocioNom)
VAR SocioPase = CALCULATE([% Precisión de Pase (Logs)], fact_chivas_mediocentros_logs[jugador] = SocioNom)
RETURN
"• " & ParejaCorta & ": " & FORMAT(PppPar, "0.00") & " PPP (" & PjPar & " PJ)" & Nl &
"• Oso ancla: " & FORMAT(OsoDef, "0.00") & " Acc.Def/90" & Nl &
"• " & SocioCorto & ": " & FORMAT(SocioPase, "0.0%") & " pase · " & FORMAT(SocioDef, "0.00") & " Def/90"
'@
        FormatString = ''
        DisplayFolder = @'
08. Ficha Colectiva Panel 2
'@
        Description = @'
Bloque dinámico de sinergia del doble pivote y división del trabajo en Chivas (3 líneas compactas).
'@
    },
    @{
        Name = @'
P2 Bloque Blindaje Zona 14
'@
        Expression = @'
VAR Z14On = [Tiros Zona 14 / 90 (Con Oso ON)]
VAR Z14Off = [Tiros Zona 14 / 90 (Sin Oso OFF)]
VAR RedPct = [% Reducción Tiros Zona 14 (ON vs OFF)]
RETURN
FORMAT(RedPct, "+0.0%;-0.0%;0.0%") & " tiros Z14 · " & FORMAT(Z14On, "0.00") & " vs " & FORMAT(Z14Off, "0.00") & "/90"
'@
        FormatString = ''
        DisplayFolder = @'
08. Ficha Colectiva Panel 2
'@
        Description = @'
Línea única dinámica de cierre del blindaje en Zona 14 equivalente al Índice Ancla del Panel 1.
'@
    },
    @{
        Name = @'
P2 Bloque Duos Chivas
'@
        Expression = @'
VAR Nl = UNICHAR(10)
VAR EraVal = IF(HASONEVALUE(fact_chivas_partidos[era_dt]), SELECTEDVALUE(fact_chivas_partidos[era_dt]), "Global")
VAR PjGov = COALESCE(CALCULATE(COUNTROWS(fact_chivas_partidos), fact_chivas_partidos[pareja_mediocampo] = "Oso + Omar Govea"), 0)
VAR PppGov = CALCULATE([Puntos por Partido (PPP)], fact_chivas_partidos[pareja_mediocampo] = "Oso + Omar Govea")
VAR PjOtros = COALESCE(CALCULATE(COUNTROWS(fact_chivas_partidos), fact_chivas_partidos[oso_estatus] = "Titular", fact_chivas_partidos[pareja_mediocampo] <> "Oso + Omar Govea"), 0)
VAR PppOtros = CALCULATE([Puntos por Partido (PPP)], fact_chivas_partidos[oso_estatus] = "Titular", fact_chivas_partidos[pareja_mediocampo] <> "Oso + Omar Govea")
VAR PjRomo = COALESCE(CALCULATE(COUNTROWS(fact_chivas_partidos), fact_chivas_partidos[pareja_mediocampo] = "Oso + Luis Romo"), 0)
VAR PppRomo = CALCULATE([Puntos por Partido (PPP)], fact_chivas_partidos[pareja_mediocampo] = "Oso + Luis Romo")
VAR DiffGov = PppGov - PppOtros
VAR PjGut = COALESCE(CALCULATE(COUNTROWS(fact_chivas_partidos), fact_chivas_partidos[pareja_mediocampo] = "Oso + Érick Gutiérrez"), 0)
VAR PppGut = CALCULATE([Puntos por Partido (PPP)], fact_chivas_partidos[pareja_mediocampo] = "Oso + Érick Gutiérrez")
VAR PjBel = COALESCE(CALCULATE(COUNTROWS(fact_chivas_partidos), fact_chivas_partidos[pareja_mediocampo] = "Oso + Fernando Beltrán"), 0)
VAR PppBel = CALCULATE([Puntos por Partido (PPP)], fact_chivas_partidos[pareja_mediocampo] = "Oso + Fernando Beltrán")
VAR PjTit = COALESCE(CALCULATE(COUNTROWS(fact_chivas_partidos), fact_chivas_partidos[oso_estatus] = "Titular"), 0)
VAR PppTit = [PPP con Oso Titular]
RETURN
IF(
    EraVal = "Pre-Milito",
    "• Oso + Guti (" & PjGut & " PJ): " & FORMAT(PppGut, "0.00") & " PPP" & Nl &
    "• Oso + Beltrán (" & PjBel & " PJ): " & FORMAT(PppBel, "0.00") & " PPP" & Nl &
    "• Oso + Govea (" & PjGov & " PJ): " & FORMAT(PppGov, "0.00") & " PPP" & Nl &
    "• Base Oso Titular (" & PjTit & " PJ): " & FORMAT(PppTit, "0.00") & " PPP",
    "• Oso + Govea (" & PjGov & " PJ): " & FORMAT(PppGov, "0.00") & " PPP" & Nl &
    "• Otros socios (" & PjOtros & " PJ): " & FORMAT(PppOtros, "0.00") & " PPP" & Nl &
    "• Oso + Romo (" & PjRomo & " PJ): " & FORMAT(PppRomo, "0.00") & " PPP" & Nl &
    "• Ventaja Govea: " & FORMAT(DiffGov, "+0.00;-0.00;0.00") & " PPP vs otros"
)
'@
        FormatString = ''
        DisplayFolder = @'
08. Ficha Colectiva Panel 2
'@
        Description = @'
Comparativa de dúos reales de Chivas sin sesgo de muestra pequeña ni de Suplente/Ausente (4 líneas).
'@
    },
    @{
        Name = @'
P2 Bloque Duplas LigaMX
'@
        Expression = @'
VAR Nl = UNICHAR(10)
VAR EraVal = IF(HASONEVALUE(fact_chivas_partidos[era_dt]), SELECTEDVALUE(fact_chivas_partidos[era_dt]), "Global")
VAR AlcObjetivo =
    SWITCH(
        EraVal,
        "Era Milito", "Era Milito (Ap25-Ap26)",
        "Pre-Milito", "Pre-Milito (Ap24-Cl25)",
        "Global (Ap24-Ap26)"
    )
VAR NClubes = CALCULATE(COUNTROWS(agg_ligamx_duplas_mediocentros), REMOVEFILTERS(agg_ligamx_duplas_mediocentros), agg_ligamx_duplas_mediocentros[alcance] = AlcObjetivo)
VAR AncVal = CALCULATE(MAX(agg_ligamx_duplas_mediocentros[indice_ancla_dupla]), REMOVEFILTERS(agg_ligamx_duplas_mediocentros), agg_ligamx_duplas_mediocentros[alcance] = AlcObjetivo, agg_ligamx_duplas_mediocentros[es_chivas] = 1)
VAR RkAnc = CALCULATE(MIN(agg_ligamx_duplas_mediocentros[ranking_ancla_dupla]), REMOVEFILTERS(agg_ligamx_duplas_mediocentros), agg_ligamx_duplas_mediocentros[alcance] = AlcObjetivo, agg_ligamx_duplas_mediocentros[es_chivas] = 1)
VAR PasVal = CALCULATE(MAX(agg_ligamx_duplas_mediocentros[pases_precisos_90_dupla]), REMOVEFILTERS(agg_ligamx_duplas_mediocentros), agg_ligamx_duplas_mediocentros[alcance] = AlcObjetivo, agg_ligamx_duplas_mediocentros[es_chivas] = 1)
VAR RkPas = CALCULATE(MIN(agg_ligamx_duplas_mediocentros[ranking_pases_dupla]), REMOVEFILTERS(agg_ligamx_duplas_mediocentros), agg_ligamx_duplas_mediocentros[alcance] = AlcObjetivo, agg_ligamx_duplas_mediocentros[es_chivas] = 1)
VAR PctVal = CALCULATE(MAX(agg_ligamx_duplas_mediocentros[pases_cmp_pct_dupla]), REMOVEFILTERS(agg_ligamx_duplas_mediocentros), agg_ligamx_duplas_mediocentros[alcance] = AlcObjetivo, agg_ligamx_duplas_mediocentros[es_chivas] = 1)
VAR TklVal = CALCULATE(MAX(agg_ligamx_duplas_mediocentros[tkl_plus_int_90_dupla]), REMOVEFILTERS(agg_ligamx_duplas_mediocentros), agg_ligamx_duplas_mediocentros[alcance] = AlcObjetivo, agg_ligamx_duplas_mediocentros[es_chivas] = 1)
RETURN
"• Índice Ancla: " & FORMAT(AncVal, "0.0") & " (#" & FORMAT(RkAnc, "0") & " de " & FORMAT(NClubes, "0") & " LMX)" & Nl &
"• Pases Prec./90: " & FORMAT(PasVal, "0.0") & " (#" & FORMAT(RkPas, "0") & " Liga MX)" & Nl &
"• Precisión: " & FORMAT(PctVal, "0.0") & "% · Tkl+Int: " & FORMAT(TklVal, "0.00")
'@
        FormatString = ''
        DisplayFolder = @'
08. Ficha Colectiva Panel 2
'@
        Description = @'
Posicionamiento real del doble pivote de Chivas frente a los 19 clubes de Liga MX (3 líneas).
'@
    },
    @{
        Name = @'
P2 Ficha Completa Colectiva
'@
        Expression = @'
[P2 Subtitulo Colectivo]
& UNICHAR(10) & UNICHAR(10) & "VS. OTROS DÚOS EN CHIVAS" & UNICHAR(10) & [P2 Bloque Duos Chivas]
& UNICHAR(10) & UNICHAR(10) & "VS. DOBLES PIVOTES LIGA MX" & UNICHAR(10) & [P2 Bloque Duplas LigaMX]
& UNICHAR(10) & UNICHAR(10) & "BLINDAJE EN ZONA 14" & UNICHAR(10) & [P2 Bloque Blindaje Zona 14]
'@
        FormatString = ''
        DisplayFolder = @'
08. Ficha Colectiva Panel 2
'@
        Description = @'
Ficha colectiva integral del Panel 2 en un solo texto multilínea dinámico (sin sesgos).
'@
    }
)

$srv = New-Object Microsoft.AnalysisServices.Tabular.Server
$srv.Connect("localhost:$port")
try {
    $m = $srv.Databases[0].Model

    # 1. Crear o actualizar tabla agg_ligamx_duplas_mediocentros en vivo
    $tblDuplas = $m.Tables.Find('agg_ligamx_duplas_mediocentros')
    if ($null -eq $tblDuplas) {
        $tblDuplas = New-Object Microsoft.AnalysisServices.Tabular.Table
        $tblDuplas.Name = 'agg_ligamx_duplas_mediocentros'
        $tblDuplas.Description = 'Benchmarking de dobles pivotes principales en los 19 clubes de Liga MX (Era Milito, Pre-Milito y Global).'
        $partD = New-Object Microsoft.AnalysisServices.Tabular.Partition
        $partD.Name = 'Partition_Duplas_LigaMX'
        $partD.Mode = [Microsoft.AnalysisServices.Tabular.ModeType]::Import
        $srcD = New-Object Microsoft.AnalysisServices.Tabular.CalculatedPartitionSource
        $srcD.Expression = $daxDuplasTable
        $partD.Source = $srcD
        $tblDuplas.Partitions.Add($partD)
        $m.Tables.Add($tblDuplas)
        Write-Host "  [+] Tabla creada: agg_ligamx_duplas_mediocentros (56 filas)"
    } else {
        $srcD = $tblDuplas.Partitions[0].Source
        if ($srcD -is [Microsoft.AnalysisServices.Tabular.CalculatedPartitionSource]) {
            $srcD.Expression = $daxDuplasTable
            Write-Host "  [~] Tabla calculada actualizada: agg_ligamx_duplas_mediocentros"
        } else {
            Write-Host "  [=] Tabla ya existente (Import): agg_ligamx_duplas_mediocentros"
        }
    }

    # 2. Upsert de columnas calculadas en fact_chivas_tiros_espacial
    foreach ($colDef in $columnasCalculadas) {
        $tbl = $m.Tables.Find($colDef.Table)
        if ($null -eq $tbl) {
            throw "No se encontró la tabla $($colDef.Table) en el modelo abierto."
        }
        $existingCol = $tbl.Columns.Find($colDef.Name)
        if ($null -eq $existingCol) {
            $newCol = New-Object Microsoft.AnalysisServices.Tabular.CalculatedColumn
            $newCol.Name = $colDef.Name
            $newCol.DataType = [Microsoft.AnalysisServices.Tabular.DataType]::String
            $newCol.Expression = $colDef.Expression.Trim()
            $newCol.SummarizeBy = [Microsoft.AnalysisServices.Tabular.AggregateFunction]::None
            $tbl.Columns.Add($newCol)
            Write-Host "  [+] Columna calculada creada: $($colDef.Table)[$($colDef.Name)]"
        } elseif ($existingCol -is [Microsoft.AnalysisServices.Tabular.CalculatedColumn]) {
            $existingCol.Expression = $colDef.Expression.Trim()
            Write-Host "  [~] Columna calculada actualizada: $($colDef.Table)[$($colDef.Name)]"
        } else {
            Write-Host "  [=] Columna ya existente: $($colDef.Table)[$($colDef.Name)]"
        }
    }

    # Guardar y calcular tabla/columnas antes de inyectar medidas dependientes
    $m.RequestRefresh([Microsoft.AnalysisServices.Tabular.RefreshType]::Calculate)
    $m.SaveChanges() | Out-Null

    # Evitar agregación accidental de IDs/rankings en tabla de duplas
    $tblDuplasRef = $m.Tables.Find('agg_ligamx_duplas_mediocentros')
    foreach ($cName in @('es_chivas', 'ranking_ancla_dupla', 'ranking_pases_dupla', 'ranking_tkl_dupla')) {
        $cObj = $tblDuplasRef.Columns.Find($cName)
        if ($null -ne $cObj) { $cObj.SummarizeBy = [Microsoft.AnalysisServices.Tabular.AggregateFunction]::None }
    }

    # 3. Upsert de 33 medidas del Panel 2 en _Medidas_DAX
    $tblMed = $m.Tables.Find('_Medidas_DAX')
    if ($null -eq $tblMed) {
        throw 'No se encontró la tabla _Medidas_DAX en el modelo abierto.'
    }

    foreach ($item in $medidas) {
        foreach ($otherTbl in @($m.Tables)) {
            if ($otherTbl.Name -ne '_Medidas_DAX') {
                $dup = $otherTbl.Measures.Find($item.Name)
                if ($null -ne $dup) {
                    $otherTbl.Measures.Remove($dup) | Out-Null
                }
            }
        }

        $ms = $tblMed.Measures.Find($item.Name)
        $esNueva = ($null -eq $ms)
        if ($esNueva) {
            $ms = New-Object Microsoft.AnalysisServices.Tabular.Measure
            $ms.Name = $item.Name
            $tblMed.Measures.Add($ms)
        }
        $ms.Expression = $item.Expression.Trim()
        if ($item.FormatString -ne '') { $ms.FormatString = $item.FormatString }
        if ($item.DisplayFolder -ne '') { $ms.DisplayFolder = $item.DisplayFolder }
        if ($item.Description -ne '') { $ms.Description = $item.Description }
        $accion = if ($esNueva) { '[+]' } else { '[~]' }
        Write-Host "  $accion Medida $($item.DisplayFolder) -> $($item.Name)"
    }

    $m.RequestRefresh([Microsoft.AnalysisServices.Tabular.RefreshType]::Calculate)
    $m.SaveChanges() | Out-Null
} finally {
    if ($srv.Connected) { $srv.Disconnect() }
}

Write-Host "`n--- Verificación DAX en vivo (ADOMD) ---" -ForegroundColor Cyan
$conn = New-Object Microsoft.AnalysisServices.AdomdClient.AdomdConnection("Data Source=localhost:$port")
$conn.Open()
try {
    $daxDuplasChv = @'
EVALUATE
SUMMARIZECOLUMNS(
    agg_ligamx_duplas_mediocentros[alcance],
    agg_ligamx_duplas_mediocentros[dupla_corta],
    agg_ligamx_duplas_mediocentros[ranking_ancla_dupla],
    agg_ligamx_duplas_mediocentros[ranking_pases_dupla],
    FILTER(agg_ligamx_duplas_mediocentros, agg_ligamx_duplas_mediocentros[es_chivas] = 1),
    "Ancla", MAX(agg_ligamx_duplas_mediocentros[indice_ancla_dupla]),
    "Pas90", MAX(agg_ligamx_duplas_mediocentros[pases_precisos_90_dupla]),
    "TklInt90", MAX(agg_ligamx_duplas_mediocentros[tkl_plus_int_90_dupla])
)
'@
    $cmdD = $conn.CreateCommand()
    $cmdD.CommandText = $daxDuplasChv
    $rdD = $cmdD.ExecuteReader()
    Write-Host "`n[1] Chivas en agg_ligamx_duplas_mediocentros:"
    while ($rdD.Read()) {
        Write-Host ("  $($rdD.GetValue(0)) | $($rdD.GetValue(1)) | Ancla=$($rdD.GetValue(4)) (#$($rdD.GetValue(2))) | Pas90=$($rdD.GetValue(5)) (#$($rdD.GetValue(3))) | Tkl+Int=$($rdD.GetValue(6))")
    }
    $rdD.Close()

    $daxFicha = @'
EVALUATE
UNION(
    ROW("Escenario", "Era Milito", "Texto", CALCULATE([P2 Ficha Completa Colectiva], fact_chivas_partidos[era_dt] = "Era Milito")),
    ROW("Escenario", "Pre-Milito", "Texto", CALCULATE([P2 Ficha Completa Colectiva], fact_chivas_partidos[era_dt] = "Pre-Milito")),
    ROW("Escenario", "Global", "Texto", [P2 Ficha Completa Colectiva])
)
'@
    $cmd2 = $conn.CreateCommand()
    $cmd2.CommandText = $daxFicha
    $rd2 = $cmd2.ExecuteReader()
    Write-Host "`n[2] P2 Ficha Completa Colectiva (sin sesgos):"
    while ($rd2.Read()) {
        Write-Host ("=== " + $rd2.GetValue(0) + " ===")
        Write-Host $rd2.GetValue(1)
    }
    $rd2.Close()

    $daxCentroides = @'
EVALUATE
TOPN(
    6,
    SUMMARIZECOLUMNS(
        fact_mediocentros_heatmap_coords[jugador],
        FILTER(fact_chivas_partidos, fact_chivas_partidos[era_dt] = "Era Milito"),
        "X_m", [Centroide X Mediocentro (m)],
        "Y_m", [Centroide Y Mediocentro (m)],
        "Toques", [Toques Mediocentro (Mapa)],
        "Color", [Color Mediocentro Mapa]
    ),
    [Toques], DESC
)
'@
    $cmdC = $conn.CreateCommand()
    $cmdC.CommandText = $daxCentroides
    $rdC = $cmdC.ExecuteReader()
    Write-Host "`n[3] Centroides Reales en Cancha (Era Milito):"
    while ($rdC.Read()) {
        Write-Host ("  $($rdC.GetValue(0)) | X=$($rdC.GetValue(1)) | Y=$($rdC.GetValue(2)) | Toques=$($rdC.GetValue(3)) | $($rdC.GetValue(4))")
    }
    $rdC.Close()

    $daxZ14 = @'
EVALUATE
UNION(
    ROW("Alcance", "Global", "Z14_ON", [Tiros Zona 14 / 90 (Con Oso ON)], "Z14_OFF", [Tiros Zona 14 / 90 (Sin Oso OFF)], "Red_Pct", [% Reducción Tiros Zona 14 (ON vs OFF)], "xGA_ON", [xGA / 90 (Con Oso ON)], "xGA_OFF", [xGA / 90 (Sin Oso OFF)]),
    ROW("Alcance", "Era Milito", "Z14_ON", CALCULATE([Tiros Zona 14 / 90 (Con Oso ON)], fact_chivas_partidos[era_dt] = "Era Milito"), "Z14_OFF", CALCULATE([Tiros Zona 14 / 90 (Sin Oso OFF)], fact_chivas_partidos[era_dt] = "Era Milito"), "Red_Pct", CALCULATE([% Reducción Tiros Zona 14 (ON vs OFF)], fact_chivas_partidos[era_dt] = "Era Milito"), "xGA_ON", CALCULATE([xGA / 90 (Con Oso ON)], fact_chivas_partidos[era_dt] = "Era Milito"), "xGA_OFF", CALCULATE([xGA / 90 (Sin Oso OFF)], fact_chivas_partidos[era_dt] = "Era Milito")),
    ROW("Alcance", "Pre-Milito", "Z14_ON", CALCULATE([Tiros Zona 14 / 90 (Con Oso ON)], fact_chivas_partidos[era_dt] = "Pre-Milito"), "Z14_OFF", CALCULATE([Tiros Zona 14 / 90 (Sin Oso OFF)], fact_chivas_partidos[era_dt] = "Pre-Milito"), "Red_Pct", CALCULATE([% Reducción Tiros Zona 14 (ON vs OFF)], fact_chivas_partidos[era_dt] = "Pre-Milito"), "xGA_ON", CALCULATE([xGA / 90 (Con Oso ON)], fact_chivas_partidos[era_dt] = "Pre-Milito"), "xGA_OFF", CALCULATE([xGA / 90 (Sin Oso OFF)], fact_chivas_partidos[era_dt] = "Pre-Milito"))
)
'@
    $cmd1 = $conn.CreateCommand()
    $cmd1.CommandText = $daxZ14
    $rd1 = $cmd1.ExecuteReader()
    Write-Host "`n[4] Blindaje Zona 14 & xGA/90:"
    while ($rd1.Read()) {
        $alc = $rd1.GetValue(0)
        $zOn = if ($rd1.IsDBNull(1)) { [double]::NaN } else { [math]::Round([double]$rd1.GetValue(1), 2) }
        $zOff = if ($rd1.IsDBNull(2)) { [double]::NaN } else { [math]::Round([double]$rd1.GetValue(2), 2) }
        $red = if ($rd1.IsDBNull(3)) { [double]::NaN } else { [math]::Round([double]$rd1.GetValue(3) * 100, 1) }
        $xOn = if ($rd1.IsDBNull(4)) { [double]::NaN } else { [math]::Round([double]$rd1.GetValue(4), 2) }
        $xOff = if ($rd1.IsDBNull(5)) { [double]::NaN } else { [math]::Round([double]$rd1.GetValue(5), 2) }
        Write-Host ("  {0,-11} | Z14 ON={1:0.00} vs OFF={2:0.00} ({3:0.0}%) | xGA ON={4:0.00} vs OFF={5:0.00}" -f $alc, $zOn, $zOff, $red, $xOn, $xOff)
    }
    $rd1.Close()
} finally {
    if ($conn.State -eq 'Open') { $conn.Close() }
}

Write-Host "`nOK: tabla agg_ligamx_duplas_mediocentros, 33 medidas y 2 columnas sincronizadas en vivo. Guarda (Ctrl + S) en Power BI Desktop." -ForegroundColor Green
