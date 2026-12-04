[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing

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

function Convert-FotoToDataUri {
    param(
        [string]$FilePath,
        [string]$FallbackUrl
    )
    if (-not $FilePath -or -not (Test-Path $FilePath)) {
        return $FallbackUrl
    }

    $jpegCodec = [System.Drawing.Imaging.ImageCodecInfo]::GetImageEncoders() | Where-Object { $_.MimeType -eq 'image/jpeg' } | Select-Object -First 1
    $img = [System.Drawing.Image]::FromFile($FilePath)
    try {
        foreach ($cfg in @(@{ Size = 200; Qual = 75 }, @{ Size = 160; Qual = 65 }, @{ Size = 136; Qual = 58 })) {
            $sz = [int]$cfg.Size
            $ql = [long]$cfg.Qual
            $bmp = New-Object System.Drawing.Bitmap($sz, $sz)
            $g = [System.Drawing.Graphics]::FromImage($bmp)
            $ms = New-Object System.IO.MemoryStream
            try {
                $g.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
                $g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
                $g.Clear([System.Drawing.Color]::White)
                $g.DrawImage($img, 0, 0, $sz, $sz)
                $ep = New-Object System.Drawing.Imaging.EncoderParameters(1)
                $ep.Param[0] = New-Object System.Drawing.Imaging.EncoderParameter([System.Drawing.Imaging.Encoder]::Quality, $ql)
                $bmp.Save($ms, $jpegCodec, $ep)
                $b64 = [Convert]::ToBase64String($ms.ToArray())
                $uri = "data:image/jpeg;base64,$b64"
                if ($uri.Length -lt 25000) {
                    return $uri
                }
            } finally {
                $ms.Dispose()
                $g.Dispose()
                $bmp.Dispose()
            }
        }
        return $FallbackUrl
    } finally {
        $img.Dispose()
    }
}

function Format-DaxStr([string]$s) {
    if ($null -eq $s) { $s = '' }
    return '"' + ($s -replace '"', '""') + '"'
}

$repoRoot = Split-Path -Parent $PSScriptRoot
$candDir = Join-Path $repoRoot 'docs\assets\candidatos'
Write-Host "Carpeta local de retratos: $candDir" -ForegroundColor Cyan

$shortlistMeta = @(
    @{
        player_id = '430764'; jugador = 'Fernando "Oso" González'; es_oso = 1;
        club = 'Chivas'; liga_origen = 'Liga MX'; categoria_scouting = '0. Referencia Base (Chivas)';
        edad = 32; es_sub23 = 0; arquetipo = 'Ancla Puro';
        minutos = 3648; indice_ancla = 66.4; ranking_ancla_ref = '#14 LMX';
        score_trabajo_fisico = 76.3; score_equilibrio_pase = 56.5;
        similitud_oso_pct = 100.0; tkl_plus_int_90 = 3.7;
        acc_def_90 = 5.66; pases_cmp_pct = 87.3;
        balones_largos_pct = 47.0; rating_txt = '7.03';
        dictamen_scouting = 'Ancla titular de Milito en Chivas (#14 LMX · -16.6% tiros Z14 ON vs OFF)'; foto_archivo = ''; foto_url_fallback = ''
    },
    @{
        player_id = '1110661'; jugador = 'Fidel Ambríz'; es_oso = 0;
        club = 'Monterrey'; liga_origen = 'Liga MX'; categoria_scouting = '1. Mexicano Sub-23 (Liga MX)';
        edad = 23; es_sub23 = 1; arquetipo = 'Recuperador Físico';
        minutos = 2535; indice_ancla = 64.6; ranking_ancla_ref = '#18 LMX';
        score_trabajo_fisico = 63.6; score_equilibrio_pase = 65.6;
        similitud_oso_pct = 55.1; tkl_plus_int_90 = 3.13;
        acc_def_90 = 5.03; pases_cmp_pct = 89.2;
        balones_largos_pct = 54.7; rating_txt = '6.70';
        dictamen_scouting = 'Clon Sub-23 más probado (55.1% similitud · 2,535'' y 89.2% pase en Rayados)'; foto_archivo = '1110661_fidel_ambriz.jpg'; foto_url_fallback = 'https://images.fotmob.com/image_resources/playerimages/1110661.png'
    },
    @{
        player_id = '1125498'; jugador = 'Jeremy Márquez'; es_oso = 0;
        club = 'Cruz Azul'; liga_origen = 'Liga MX'; categoria_scouting = '3. Mexicano Edad Pico (Liga MX)';
        edad = 26; es_sub23 = 0; arquetipo = 'Recuperador Físico';
        minutos = 3350; indice_ancla = 56.8; ranking_ancla_ref = '#29 LMX';
        score_trabajo_fisico = 66.1; score_equilibrio_pase = 47.5;
        similitud_oso_pct = 48.8; tkl_plus_int_90 = 3.29;
        acc_def_90 = 4.58; pases_cmp_pct = 86.4;
        balones_largos_pct = 51.4; rating_txt = '7.11';
        dictamen_scouting = 'Alta similitud táctica en presión intermedia (48.8% sim. · 3,350'' en Cruz Azul)'; foto_archivo = '1125498_jeremy_marquez.jpg'; foto_url_fallback = 'https://images.fotmob.com/image_resources/playerimages/1125498.png'
    },
    @{
        player_id = '1222037'; jugador = 'Luis Gabriel Rey'; es_oso = 0;
        club = 'Puebla'; liga_origen = 'Liga MX'; categoria_scouting = '3. Mexicano Edad Pico (Liga MX)';
        edad = 24; es_sub23 = 0; arquetipo = 'Recuperador Físico';
        minutos = 2233; indice_ancla = 59.2; ranking_ancla_ref = '#24 LMX';
        score_trabajo_fisico = 66.0; score_equilibrio_pase = 52.5;
        similitud_oso_pct = 45.3; tkl_plus_int_90 = 3.16;
        acc_def_90 = 7.18; pases_cmp_pct = 84.3;
        balones_largos_pct = 58.7; rating_txt = '6.76';
        dictamen_scouting = 'Opción interna DM/CB ya conocida en casa (45.3% sim. · perfil físico)'; foto_archivo = '1222037_luis_gabriel_rey.jpg'; foto_url_fallback = 'https://images.fotmob.com/image_resources/playerimages/1222037.png'
    },
    @{
        player_id = '1239856'; jugador = 'Salvador Mariscal'; es_oso = 0;
        club = 'Santos Laguna'; liga_origen = 'Liga MX'; categoria_scouting = '1. Mexicano Sub-23 (Liga MX)';
        edad = 23; es_sub23 = 1; arquetipo = 'Ancla Puro';
        minutos = 1161; indice_ancla = 65.0; ranking_ancla_ref = '#17 LMX';
        score_trabajo_fisico = 70.0; score_equilibrio_pase = 60.0;
        similitud_oso_pct = 40.5; tkl_plus_int_90 = 3.97;
        acc_def_90 = 5.67; pases_cmp_pct = 87.5;
        balones_largos_pct = 57.6; rating_txt = 'N/D';
        dictamen_scouting = 'Ancla puro calcado al perfil Oso (3.97 Tkl+Int/90 · 57.6% pase largo)'; foto_archivo = '1239856_salvador_mariscal.jpg'; foto_url_fallback = 'https://images.fotmob.com/image_resources/playerimages/1239856.png'
    },
    @{
        player_id = '1520968'; jugador = 'Víctor Ríos'; es_oso = 0;
        club = 'Atlas'; liga_origen = 'Liga MX'; categoria_scouting = '1. Mexicano Sub-23 (Liga MX)';
        edad = 22; es_sub23 = 1; arquetipo = 'Recuperador Físico';
        minutos = 2030; indice_ancla = 53.8; ranking_ancla_ref = '#36 LMX';
        score_trabajo_fisico = 78.4; score_equilibrio_pase = 29.1;
        similitud_oso_pct = 37.1; tkl_plus_int_90 = 3.75;
        acc_def_90 = 7.33; pases_cmp_pct = 84.2;
        balones_largos_pct = 55.2; rating_txt = '6.73';
        dictamen_scouting = 'Recuperador físico rodado en 1ra (3.75 Tkl+Int/90 · 2,030'' con Atlas)'; foto_archivo = '1520968_victor_rios.jpg'; foto_url_fallback = 'https://images.fotmob.com/image_resources/playerimages/1520968.png'
    },
    @{
        player_id = '971628'; jugador = 'Érik Lira'; es_oso = 0;
        club = 'Cruz Azul'; liga_origen = 'Liga MX'; categoria_scouting = '3. Mexicano Edad Pico (Liga MX)';
        edad = 26; es_sub23 = 0; arquetipo = 'Organizador / Regista';
        minutos = 4084; indice_ancla = 58.5; ranking_ancla_ref = '#25 LMX';
        score_trabajo_fisico = 44.1; score_equilibrio_pase = 72.9;
        similitud_oso_pct = 36.1; tkl_plus_int_90 = 2.33;
        acc_def_90 = 4.5; pases_cmp_pct = 89.2;
        balones_largos_pct = 53.2; rating_txt = '7.01';
        dictamen_scouting = 'Organizador consolidado con 4,084'' y 89.2% pase; menor volumen de choque'; foto_archivo = '971628_erik_lira.jpg'; foto_url_fallback = 'https://images.fotmob.com/image_resources/playerimages/971628.png'
    },
    @{
        player_id = '1572849'; jugador = 'César Garza'; es_oso = 0;
        club = 'Pumas'; liga_origen = 'Liga MX'; categoria_scouting = '1. Mexicano Sub-23 (Liga MX)';
        edad = 21; es_sub23 = 1; arquetipo = 'Ancla Puro';
        minutos = 1296; indice_ancla = 79.6; ranking_ancla_ref = '#2 LMX';
        score_trabajo_fisico = 86.9; score_equilibrio_pase = 72.3;
        similitud_oso_pct = 32.9; tkl_plus_int_90 = 4.76;
        acc_def_90 = 6.94; pases_cmp_pct = 89.0;
        balones_largos_pct = 62.6; rating_txt = '6.79';
        dictamen_scouting = 'Techo defensivo #1 Sub-21 de México (#2 Índice Ancla LMX · 4.76 Tkl+Int/90)'; foto_archivo = '1572849_cesar_garza.jpg'; foto_url_fallback = 'https://images.fotmob.com/image_resources/playerimages/1572849.png'
    },
    @{
        player_id = '950681'; jugador = 'Marcel Ruíz'; es_oso = 0;
        club = 'Toluca'; liga_origen = 'Liga MX'; categoria_scouting = '3. Mexicano Edad Pico (Liga MX)';
        edad = 26; es_sub23 = 0; arquetipo = 'Pivote Completo / Élite';
        minutos = 2651; indice_ancla = 70.2; ranking_ancla_ref = '#12 LMX';
        score_trabajo_fisico = 74.1; score_equilibrio_pase = 66.4;
        similitud_oso_pct = 31.1; tkl_plus_int_90 = 3.68;
        acc_def_90 = 5.29; pases_cmp_pct = 86.2;
        balones_largos_pct = 67.8; rating_txt = '7.49';
        dictamen_scouting = 'Salto de calidad élite en plenitud (70.2 Índice Ancla · 67.8% pase largo)'; foto_archivo = '950681_marcel_ruiz.jpg'; foto_url_fallback = 'https://images.fotmob.com/image_resources/playerimages/950681.png'
    },
    @{
        player_id = '1125520'; jugador = 'Saúl Zamora'; es_oso = 0;
        club = 'CD Tapatío'; liga_origen = 'CD Tapatío · Expansión MX'; categoria_scouting = '2. Cantera / Expansión Sub-23';
        edad = 23; es_sub23 = 1; arquetipo = 'Organizador Zurdo (Cantera)';
        minutos = 1008; indice_ancla = 54.2; ranking_ancla_ref = 'Ref. ExpMX (vs 77 LMX)';
        score_trabajo_fisico = 39.3; score_equilibrio_pase = 69.2;
        similitud_oso_pct = 28.8; tkl_plus_int_90 = 2.14;
        acc_def_90 = 4.64; pases_cmp_pct = 88.0;
        balones_largos_pct = 64.9; rating_txt = '6.71';
        dictamen_scouting = 'Ancla más rodado del Tapatío (1,008'' Ap26 · 88.0% pase · 64.9% pase largo)'; foto_archivo = '1125520_saul_zamora.jpg'; foto_url_fallback = 'https://images.fotmob.com/image_resources/playerimages/1125520.png'
    },
    @{
        player_id = '9900001'; jugador = 'Germán Padilla'; es_oso = 0;
        club = 'Dorados de Sinaloa'; liga_origen = 'Expansión MX'; categoria_scouting = '2. Cantera / Expansión Sub-23';
        edad = 19; es_sub23 = 1; arquetipo = 'Ancla Puro (Expansión MX)';
        minutos = 879; indice_ancla = 63.0; ranking_ancla_ref = 'Ref. ExpMX (vs 77 LMX)';
        score_trabajo_fisico = 84.4; score_equilibrio_pase = 41.6;
        similitud_oso_pct = 25.0; tkl_plus_int_90 = 4.15;
        acc_def_90 = 7.2; pases_cmp_pct = 83.0;
        balones_largos_pct = 60.9; rating_txt = '6.89';
        dictamen_scouting = 'Ancla #1 Sub-20 de Expansión (4.15 Tkl+Int/90 · 7.20 Acc.Def/90 · 60.9% largo)'; foto_archivo = '9900001_german_padilla.jpg'; foto_url_fallback = ''
    },
    @{
        player_id = '1801113'; jugador = 'Samir Inda'; es_oso = 0;
        club = 'CD Tapatío / Chivas'; liga_origen = 'CD Tapatío · Expansión MX'; categoria_scouting = '2. Cantera / Expansión Sub-23';
        edad = 19; es_sub23 = 1; arquetipo = 'Pivote Zurdo (Cantera)';
        minutos = 360; indice_ancla = 55.5; ranking_ancla_ref = 'Ref. ExpMX (vs 77 LMX)';
        score_trabajo_fisico = 56.8; score_equilibrio_pase = 54.1;
        similitud_oso_pct = 21.7; tkl_plus_int_90 = 2.75;
        acc_def_90 = 3.5; pases_cmp_pct = 88.0;
        balones_largos_pct = 45.0; rating_txt = '7.12';
        dictamen_scouting = 'Joya zurda de casa (19a · 7.12 FotMob · 8.00 recup/90 · 88.0% pase · 6 bancas 1ra)'; foto_archivo = '1801113_samir_inda.jpg'; foto_url_fallback = 'https://images.fotmob.com/image_resources/playerimages/1801113.png'
    }
)

$tuplesShortlist = New-Object System.Collections.Generic.List[string]
foreach ($item in $shortlistMeta) {
    $rutaImg = if ($item.foto_archivo) { Join-Path $candDir $item.foto_archivo } else { '' }
    $fotoUri = Convert-FotoToDataUri -FilePath $rutaImg -FallbackUrl $item.foto_url_fallback
    Write-Host ("  [Foto] {0,-23} -> {1} chars" -f $item.jugador, $fotoUri.Length)
    $vals = @(
        (Format-DaxStr $item.player_id),
        (Format-DaxStr $item.jugador),
        [string]$item.es_oso,
        (Format-DaxStr $item.club),
        (Format-DaxStr $item.liga_origen),
        (Format-DaxStr $item.categoria_scouting),
        [string]$item.edad,
        [string]$item.es_sub23,
        (Format-DaxStr $item.arquetipo),
        [string]$item.minutos,
        [string]::Format([System.Globalization.CultureInfo]::InvariantCulture, '{0}', $item.indice_ancla),
        (Format-DaxStr $item.ranking_ancla_ref),
        [string]::Format([System.Globalization.CultureInfo]::InvariantCulture, '{0}', $item.score_trabajo_fisico),
        [string]::Format([System.Globalization.CultureInfo]::InvariantCulture, '{0}', $item.score_equilibrio_pase),
        [string]::Format([System.Globalization.CultureInfo]::InvariantCulture, '{0}', $item.similitud_oso_pct),
        [string]::Format([System.Globalization.CultureInfo]::InvariantCulture, '{0}', $item.tkl_plus_int_90),
        [string]::Format([System.Globalization.CultureInfo]::InvariantCulture, '{0}', $item.acc_def_90),
        [string]::Format([System.Globalization.CultureInfo]::InvariantCulture, '{0}', $item.pases_cmp_pct),
        [string]::Format([System.Globalization.CultureInfo]::InvariantCulture, '{0}', $item.balones_largos_pct),
        (Format-DaxStr $item.rating_txt),
        (Format-DaxStr $item.dictamen_scouting),
        (Format-DaxStr $fotoUri)
    )
    $tuplesShortlist.Add("        { " + ($vals -join ', ') + " }")
}

$daxShortlistTable = @"
DATATABLE(
    "player_id", STRING,
    "jugador", STRING,
    "es_oso", INTEGER,
    "club", STRING,
    "liga_origen", STRING,
    "categoria_scouting", STRING,
    "edad", INTEGER,
    "es_sub23", INTEGER,
    "arquetipo", STRING,
    "minutos", INTEGER,
    "indice_ancla", DOUBLE,
    "ranking_ancla_ref", STRING,
    "score_trabajo_fisico", DOUBLE,
    "score_equilibrio_pase", DOUBLE,
    "similitud_oso_pct", DOUBLE,
    "tkl_plus_int_90", DOUBLE,
    "acc_def_90", DOUBLE,
    "pases_cmp_pct", DOUBLE,
    "balones_largos_pct", DOUBLE,
    "rating_txt", STRING,
    "dictamen_scouting", STRING,
    "foto_base64", STRING,
    {
$($tuplesShortlist -join ",`n")
    }
)
"@

$daxRadarTable = @'
DATATABLE(
    "jugador_eje_id", STRING,
    "player_id", STRING,
    "jugador", STRING,
    "orden_eje", INTEGER,
    "eje_radar", STRING,
    "valor_real", DOUBLE,
    "percentil_0_100", DOUBLE,
    {
        { "0_1", "0", "Mediana Top 50 Liga MX", 1, "Entradas / 90", 1.98, 64.6 },
        { "0_2", "0", "Mediana Top 50 Liga MX", 2, "Intercepciones / 90", 1.04, 63.6 },
        { "0_3", "0", "Mediana Top 50 Liga MX", 3, "Acc. Defensivas / 90", 5.18, 63.6 },
        { "0_4", "0", "Mediana Top 50 Liga MX", 4, "Recuperaciones / 90", 4.55, 53.9 },
        { "0_5", "0", "Mediana Top 50 Liga MX", 5, "Pases Precisos / 90", 42.07, 65.6 },
        { "0_6", "0", "Mediana Top 50 Liga MX", 6, "% Precisión Pase", 87.4, 68.2 },
        { "0_7", "0", "Mediana Top 50 Liga MX", 7, "% Pase Largo", 59.33, 58.4 },
        { "0_8", "0", "Mediana Top 50 Liga MX", 8, "Ocasiones Creadas / 90", 0.65, 40.3 },
        { "430764_1", "430764", "Fernando ""Oso"" González", 1, "Entradas / 90", 2.32, 86.4 },
        { "430764_2", "430764", "Fernando ""Oso"" González", 2, "Intercepciones / 90", 1.38, 85.7 },
        { "430764_3", "430764", "Fernando ""Oso"" González", 3, "Acc. Defensivas / 90", 5.66, 77.9 },
        { "430764_4", "430764", "Fernando ""Oso"" González", 4, "Recuperaciones / 90", 4.1, 31.8 },
        { "430764_5", "430764", "Fernando ""Oso"" González", 5, "Pases Precisos / 90", 51.26, 89.6 },
        { "430764_6", "430764", "Fernando ""Oso"" González", 6, "% Precisión Pase", 87.28, 64.9 },
        { "430764_7", "430764", "Fernando ""Oso"" González", 7, "% Pase Largo", 47.04, 7.8 },
        { "430764_8", "430764", "Fernando ""Oso"" González", 8, "Ocasiones Creadas / 90", 0.85, 48.1 },
        { "1572849_1", "1572849", "César Garza", 1, "Entradas / 90", 2.51, 92.2 },
        { "1572849_2", "1572849", "César Garza", 2, "Intercepciones / 90", 2.24, 100.0 },
        { "1572849_3", "1572849", "César Garza", 3, "Acc. Defensivas / 90", 6.94, 90.9 },
        { "1572849_4", "1572849", "César Garza", 4, "Recuperaciones / 90", 4.33, 42.9 },
        { "1572849_5", "1572849", "César Garza", 5, "Pases Precisos / 90", 41.33, 59.7 },
        { "1572849_6", "1572849", "César Garza", 6, "% Precisión Pase", 88.96, 83.1 },
        { "1572849_7", "1572849", "César Garza", 7, "% Pase Largo", 62.6, 70.1 },
        { "1572849_8", "1572849", "César Garza", 8, "Ocasiones Creadas / 90", 0.27, 5.2 },
        { "1110661_1", "1110661", "Fidel Ambríz", 1, "Entradas / 90", 1.99, 65.6 },
        { "1110661_2", "1110661", "Fidel Ambríz", 2, "Intercepciones / 90", 1.14, 68.8 },
        { "1110661_3", "1110661", "Fidel Ambríz", 3, "Acc. Defensivas / 90", 5.03, 59.1 },
        { "1110661_4", "1110661", "Fidel Ambríz", 4, "Recuperaciones / 90", 4.56, 54.5 },
        { "1110661_5", "1110661", "Fidel Ambríz", 5, "Pases Precisos / 90", 44.21, 71.4 },
        { "1110661_6", "1110661", "Fidel Ambríz", 6, "% Precisión Pase", 89.18, 86.4 },
        { "1110661_7", "1110661", "Fidel Ambríz", 7, "% Pase Largo", 54.73, 33.1 },
        { "1110661_8", "1110661", "Fidel Ambríz", 8, "Ocasiones Creadas / 90", 0.5, 25.3 },
        { "1239856_1", "1239856", "Salvador Mariscal", 1, "Entradas / 90", 2.1, 73.4 },
        { "1239856_2", "1239856", "Salvador Mariscal", 2, "Intercepciones / 90", 1.87, 93.5 },
        { "1239856_3", "1239856", "Salvador Mariscal", 3, "Acc. Defensivas / 90", 5.67, 79.2 },
        { "1239856_4", "1239856", "Salvador Mariscal", 4, "Recuperaciones / 90", 2.84, 2.6 },
        { "1239856_5", "1239856", "Salvador Mariscal", 5, "Pases Precisos / 90", 38.16, 46.8 },
        { "1239856_6", "1239856", "Salvador Mariscal", 6, "% Precisión Pase", 87.55, 71.4 },
        { "1239856_7", "1239856", "Salvador Mariscal", 7, "% Pase Largo", 57.6, 48.1 },
        { "1239856_8", "1239856", "Salvador Mariscal", 8, "Ocasiones Creadas / 90", 0.37, 9.1 },
        { "1520968_1", "1520968", "Víctor Ríos", 1, "Entradas / 90", 2.37, 89.6 },
        { "1520968_2", "1520968", "Víctor Ríos", 2, "Intercepciones / 90", 1.37, 83.8 },
        { "1520968_3", "1520968", "Víctor Ríos", 3, "Acc. Defensivas / 90", 7.33, 96.1 },
        { "1520968_4", "1520968", "Víctor Ríos", 4, "Recuperaciones / 90", 3.64, 18.2 },
        { "1520968_5", "1520968", "Víctor Ríos", 5, "Pases Precisos / 90", 29.62, 22.1 },
        { "1520968_6", "1520968", "Víctor Ríos", 6, "% Precisión Pase", 84.17, 32.5 },
        { "1520968_7", "1520968", "Víctor Ríos", 7, "% Pase Largo", 55.22, 37.7 },
        { "1520968_8", "1520968", "Víctor Ríos", 8, "Ocasiones Creadas / 90", 0.15, 1.3 },
        { "950681_1", "950681", "Marcel Ruíz", 1, "Entradas / 90", 2.72, 96.1 },
        { "950681_2", "950681", "Marcel Ruíz", 2, "Intercepciones / 90", 0.96, 52.6 },
        { "950681_3", "950681", "Marcel Ruíz", 3, "Acc. Defensivas / 90", 5.29, 68.8 },
        { "950681_4", "950681", "Marcel Ruíz", 4, "Recuperaciones / 90", 5.33, 72.7 },
        { "950681_5", "950681", "Marcel Ruíz", 5, "Pases Precisos / 90", 51.46, 90.9 },
        { "950681_6", "950681", "Marcel Ruíz", 6, "% Precisión Pase", 86.22, 50.6 },
        { "950681_7", "950681", "Marcel Ruíz", 7, "% Pase Largo", 67.79, 92.2 },
        { "950681_8", "950681", "Marcel Ruíz", 8, "Ocasiones Creadas / 90", 1.67, 83.1 },
        { "971628_1", "971628", "Érik Lira", 1, "Entradas / 90", 1.57, 32.5 },
        { "971628_2", "971628", "Érik Lira", 2, "Intercepciones / 90", 0.76, 35.1 },
        { "971628_3", "971628", "Érik Lira", 3, "Acc. Defensivas / 90", 4.5, 48.1 },
        { "971628_4", "971628", "Érik Lira", 4, "Recuperaciones / 90", 5.7, 83.8 },
        { "971628_5", "971628", "Érik Lira", 5, "Pases Precisos / 90", 47.22, 81.8 },
        { "971628_6", "971628", "Érik Lira", 6, "% Precisión Pase", 89.18, 86.4 },
        { "971628_7", "971628", "Érik Lira", 7, "% Pase Largo", 53.16, 24.7 },
        { "971628_8", "971628", "Érik Lira", 8, "Ocasiones Creadas / 90", 0.48, 20.8 },
        { "1125498_1", "1125498", "Jeremy Márquez", 1, "Entradas / 90", 1.9, 55.8 },
        { "1125498_2", "1125498", "Jeremy Márquez", 2, "Intercepciones / 90", 1.39, 87.0 },
        { "1125498_3", "1125498", "Jeremy Márquez", 3, "Acc. Defensivas / 90", 4.58, 50.0 },
        { "1125498_4", "1125498", "Jeremy Márquez", 4, "Recuperaciones / 90", 5.18, 70.1 },
        { "1125498_5", "1125498", "Jeremy Márquez", 5, "Pases Precisos / 90", 39.11, 53.2 },
        { "1125498_6", "1125498", "Jeremy Márquez", 6, "% Precisión Pase", 86.39, 53.2 },
        { "1125498_7", "1125498", "Jeremy Márquez", 7, "% Pase Largo", 51.44, 20.8 },
        { "1125498_8", "1125498", "Jeremy Márquez", 8, "Ocasiones Creadas / 90", 1.19, 63.6 },
        { "1222037_1", "1222037", "Luis Gabriel Rey", 1, "Entradas / 90", 2.08, 70.1 },
        { "1222037_2", "1222037", "Luis Gabriel Rey", 2, "Intercepciones / 90", 1.08, 65.6 },
        { "1222037_3", "1222037", "Luis Gabriel Rey", 3, "Acc. Defensivas / 90", 7.18, 92.2 },
        { "1222037_4", "1222037", "Luis Gabriel Rey", 4, "Recuperaciones / 90", 3.85, 22.1 },
        { "1222037_5", "1222037", "Luis Gabriel Rey", 5, "Pases Precisos / 90", 43.45, 68.8 },
        { "1222037_6", "1222037", "Luis Gabriel Rey", 6, "% Precisión Pase", 84.33, 36.4 },
        { "1222037_7", "1222037", "Luis Gabriel Rey", 7, "% Pase Largo", 58.71, 55.8 },
        { "1222037_8", "1222037", "Luis Gabriel Rey", 8, "Ocasiones Creadas / 90", 0.49, 22.1 },
        { "1801113_1", "1801113", "Samir Inda", 1, "Entradas / 90", 1.75, 45.5 },
        { "1801113_2", "1801113", "Samir Inda", 2, "Intercepciones / 90", 1.0, 59.7 },
        { "1801113_3", "1801113", "Samir Inda", 3, "Acc. Defensivas / 90", 3.5, 22.1 },
        { "1801113_4", "1801113", "Samir Inda", 4, "Recuperaciones / 90", 8.0, 100.0 },
        { "1801113_5", "1801113", "Samir Inda", 5, "Pases Precisos / 90", 49.5, 87.0 },
        { "1801113_6", "1801113", "Samir Inda", 6, "% Precisión Pase", 88.0, 74.0 },
        { "1801113_7", "1801113", "Samir Inda", 7, "% Pase Largo", 45.0, 1.3 },
        { "1801113_8", "1801113", "Samir Inda", 8, "Ocasiones Creadas / 90", 1.0, 55.8 },
        { "1125520_1", "1125520", "Saúl Zamora", 1, "Entradas / 90", 1.25, 14.3 },
        { "1125520_2", "1125520", "Saúl Zamora", 2, "Intercepciones / 90", 0.89, 45.5 },
        { "1125520_3", "1125520", "Saúl Zamora", 3, "Acc. Defensivas / 90", 4.64, 51.9 },
        { "1125520_4", "1125520", "Saúl Zamora", 4, "Recuperaciones / 90", 4.46, 45.5 },
        { "1125520_5", "1125520", "Saúl Zamora", 5, "Pases Precisos / 90", 40.63, 53.2 },
        { "1125520_6", "1125520", "Saúl Zamora", 6, "% Precisión Pase", 88.0, 74.0 },
        { "1125520_7", "1125520", "Saúl Zamora", 7, "% Pase Largo", 64.9, 80.5 },
        { "1125520_8", "1125520", "Saúl Zamora", 8, "Ocasiones Creadas / 90", 1.25, 64.9 },
        { "9900001_1", "9900001", "Germán Padilla", 1, "Entradas / 90", 1.95, 62.3 },
        { "9900001_2", "9900001", "Germán Padilla", 2, "Intercepciones / 90", 2.2, 98.7 },
        { "9900001_3", "9900001", "Germán Padilla", 3, "Acc. Defensivas / 90", 7.2, 92.2 },
        { "9900001_5", "9900001", "Germán Padilla", 5, "Pases Precisos / 90", 33.5, 32.5 },
        { "9900001_6", "9900001", "Germán Padilla", 6, "% Precisión Pase", 83.0, 27.3 },
        { "9900001_7", "9900001", "Germán Padilla", 7, "% Pase Largo", 60.9, 64.9 }
    }
)
'@

$medidas = @(
    @{
        Name = @'
P3 Foto Candidato
'@
        Expression = @'
VAR JugSel =
    IF(
        HASONEVALUE(agg_panel3_shortlist_11[jugador]),
        SELECTEDVALUE(agg_panel3_shortlist_11[jugador]),
        IF(
            CALCULATE(COUNTROWS(agg_panel3_shortlist_11), agg_panel3_shortlist_11[jugador] = "Fidel Ambríz") > 0,
            "Fidel Ambríz",
            CALCULATE(MIN(agg_panel3_shortlist_11[jugador]), agg_panel3_shortlist_11[es_oso] = 0)
        )
    )
RETURN
CALCULATE(
    MAX(agg_panel3_shortlist_11[foto_base64]),
    REMOVEFILTERS(agg_panel3_shortlist_11),
    agg_panel3_shortlist_11[jugador] = JugSel
)
'@
        FormatString = ''
        DataCategory = @'
ImageUrl
'@
        DisplayFolder = @'
09. Panel 3 · Scouting H2H
'@
        Description = @'
Retrato circular Base64 del candidato seleccionado en el Panel 3 (con fallback a URL si no existe en local).
'@
    },
    @{
        Name = @'
P3 Subtitulo Candidato
'@
        Expression = @'
VAR JugSel =
    IF(
        HASONEVALUE(agg_panel3_shortlist_11[jugador]),
        SELECTEDVALUE(agg_panel3_shortlist_11[jugador]),
        IF(
            CALCULATE(COUNTROWS(agg_panel3_shortlist_11), agg_panel3_shortlist_11[jugador] = "Fidel Ambríz") > 0,
            "Fidel Ambríz",
            CALCULATE(MIN(agg_panel3_shortlist_11[jugador]), agg_panel3_shortlist_11[es_oso] = 0)
        )
    )
VAR Club = CALCULATE(MAX(agg_panel3_shortlist_11[club]), REMOVEFILTERS(agg_panel3_shortlist_11), agg_panel3_shortlist_11[jugador] = JugSel)
VAR Liga = CALCULATE(MAX(agg_panel3_shortlist_11[liga_origen]), REMOVEFILTERS(agg_panel3_shortlist_11), agg_panel3_shortlist_11[jugador] = JugSel)
VAR Edad = CALCULATE(MAX(agg_panel3_shortlist_11[edad]), REMOVEFILTERS(agg_panel3_shortlist_11), agg_panel3_shortlist_11[jugador] = JugSel)
VAR Mins = CALCULATE(MAX(agg_panel3_shortlist_11[minutos]), REMOVEFILTERS(agg_panel3_shortlist_11), agg_panel3_shortlist_11[jugador] = JugSel)
VAR RankRef = CALCULATE(MAX(agg_panel3_shortlist_11[ranking_ancla_ref]), REMOVEFILTERS(agg_panel3_shortlist_11), agg_panel3_shortlist_11[jugador] = JugSel)
RETURN
UPPER(JugSel) & UNICHAR(10) & Club & " · " & Edad & " años" & UNICHAR(10) & Liga & " · " & FORMAT(Mins, "#,##0") & "' (" & RankRef & ")"
'@
        FormatString = ''
        DataCategory = ''
        DisplayFolder = @'
09. Panel 3 · Scouting H2H
'@
        Description = @'
Encabezado dinámico de ficha biográfica del candidato seleccionado para la barra roja del Panel 3.
'@
    },
    @{
        Name = @'
P3 Bloque H2H vs Oso
'@
        Expression = @'
VAR JugSel =
    IF(
        HASONEVALUE(agg_panel3_shortlist_11[jugador]),
        SELECTEDVALUE(agg_panel3_shortlist_11[jugador]),
        IF(
            CALCULATE(COUNTROWS(agg_panel3_shortlist_11), agg_panel3_shortlist_11[jugador] = "Fidel Ambríz") > 0,
            "Fidel Ambríz",
            CALCULATE(MIN(agg_panel3_shortlist_11[jugador]), agg_panel3_shortlist_11[es_oso] = 0)
        )
    )
VAR Nl = UNICHAR(10)
VAR CandAnc = CALCULATE(MAX(agg_panel3_shortlist_11[indice_ancla]), REMOVEFILTERS(agg_panel3_shortlist_11), agg_panel3_shortlist_11[jugador] = JugSel)
VAR OsoAnc  = CALCULATE(MAX(agg_panel3_shortlist_11[indice_ancla]), REMOVEFILTERS(agg_panel3_shortlist_11), agg_panel3_shortlist_11[es_oso] = 1)
VAR CandTkl = CALCULATE(MAX(agg_panel3_shortlist_11[tkl_plus_int_90]), REMOVEFILTERS(agg_panel3_shortlist_11), agg_panel3_shortlist_11[jugador] = JugSel)
VAR OsoTkl  = CALCULATE(MAX(agg_panel3_shortlist_11[tkl_plus_int_90]), REMOVEFILTERS(agg_panel3_shortlist_11), agg_panel3_shortlist_11[es_oso] = 1)
VAR CandPas = CALCULATE(MAX(agg_panel3_shortlist_11[pases_cmp_pct]), REMOVEFILTERS(agg_panel3_shortlist_11), agg_panel3_shortlist_11[jugador] = JugSel)
VAR OsoPas  = CALCULATE(MAX(agg_panel3_shortlist_11[pases_cmp_pct]), REMOVEFILTERS(agg_panel3_shortlist_11), agg_panel3_shortlist_11[es_oso] = 1)
VAR CandLrg = CALCULATE(MAX(agg_panel3_shortlist_11[balones_largos_pct]), REMOVEFILTERS(agg_panel3_shortlist_11), agg_panel3_shortlist_11[jugador] = JugSel)
VAR OsoLrg  = CALCULATE(MAX(agg_panel3_shortlist_11[balones_largos_pct]), REMOVEFILTERS(agg_panel3_shortlist_11), agg_panel3_shortlist_11[es_oso] = 1)
RETURN
"• Índice Ancla: " & FORMAT(CandAnc, "0.0") & " vs " & FORMAT(OsoAnc, "0.0") & Nl &
"• Tkl + Int / 90: " & FORMAT(CandTkl, "0.00") & " vs " & FORMAT(OsoTkl, "0.00") & Nl &
"• Precisión Pase: " & FORMAT(CandPas, "0.0") & "% vs " & FORMAT(OsoPas, "0.0") & "%" & Nl &
"• Pase Largo: " & FORMAT(CandLrg, "0.0") & "% vs " & FORMAT(OsoLrg, "0.0") & "%"
'@
        FormatString = ''
        DataCategory = ''
        DisplayFolder = @'
09. Panel 3 · Scouting H2H
'@
        Description = @'
Comparativa directa cara a cara (4 líneas) entre el candidato elegido y el Oso González.
'@
    },
    @{
        Name = @'
P3 Bloque Dictamen Sucesion
'@
        Expression = @'
VAR JugSel =
    IF(
        HASONEVALUE(agg_panel3_shortlist_11[jugador]),
        SELECTEDVALUE(agg_panel3_shortlist_11[jugador]),
        IF(
            CALCULATE(COUNTROWS(agg_panel3_shortlist_11), agg_panel3_shortlist_11[jugador] = "Fidel Ambríz") > 0,
            "Fidel Ambríz",
            CALCULATE(MIN(agg_panel3_shortlist_11[jugador]), agg_panel3_shortlist_11[es_oso] = 0)
        )
    )
VAR Arq = CALCULATE(MAX(agg_panel3_shortlist_11[arquetipo]), REMOVEFILTERS(agg_panel3_shortlist_11), agg_panel3_shortlist_11[jugador] = JugSel)
VAR Dic = CALCULATE(MAX(agg_panel3_shortlist_11[dictamen_scouting]), REMOVEFILTERS(agg_panel3_shortlist_11), agg_panel3_shortlist_11[jugador] = JugSel)
RETURN
"Perfil: " & Arq & UNICHAR(10) & Dic
'@
        FormatString = ''
        DataCategory = ''
        DisplayFolder = @'
09. Panel 3 · Scouting H2H
'@
        Description = @'
Arquetipo táctico y dictamen de scouting dinámico para el candidato seleccionado.
'@
    },
    @{
        Name = @'
P3 KPI · % Similitud con Oso
'@
        Expression = @'
VAR JugSel =
    IF(
        HASONEVALUE(agg_panel3_shortlist_11[jugador]),
        SELECTEDVALUE(agg_panel3_shortlist_11[jugador]),
        IF(
            CALCULATE(COUNTROWS(agg_panel3_shortlist_11), agg_panel3_shortlist_11[jugador] = "Fidel Ambríz") > 0,
            "Fidel Ambríz",
            CALCULATE(MIN(agg_panel3_shortlist_11[jugador]), agg_panel3_shortlist_11[es_oso] = 0)
        )
    )
RETURN
DIVIDE(
    CALCULATE(MAX(agg_panel3_shortlist_11[similitud_oso_pct]), REMOVEFILTERS(agg_panel3_shortlist_11), agg_panel3_shortlist_11[jugador] = JugSel),
    100,
    BLANK()
)
'@
        FormatString = @'
0.0%
'@
        DataCategory = ''
        DisplayFolder = @'
09. Panel 3 · Scouting H2H
'@
        Description = @'
Porcentaje de similitud táctica euclidiana (8 ejes) del candidato elegido frente al Oso González.
'@
    },
    @{
        Name = @'
P3 KPI · Delta Índice Ancla (vs Oso)
'@
        Expression = @'
VAR JugSel =
    IF(
        HASONEVALUE(agg_panel3_shortlist_11[jugador]),
        SELECTEDVALUE(agg_panel3_shortlist_11[jugador]),
        IF(
            CALCULATE(COUNTROWS(agg_panel3_shortlist_11), agg_panel3_shortlist_11[jugador] = "Fidel Ambríz") > 0,
            "Fidel Ambríz",
            CALCULATE(MIN(agg_panel3_shortlist_11[jugador]), agg_panel3_shortlist_11[es_oso] = 0)
        )
    )
VAR CandAnc = CALCULATE(MAX(agg_panel3_shortlist_11[indice_ancla]), REMOVEFILTERS(agg_panel3_shortlist_11), agg_panel3_shortlist_11[jugador] = JugSel)
VAR OsoAnc  = CALCULATE(MAX(agg_panel3_shortlist_11[indice_ancla]), REMOVEFILTERS(agg_panel3_shortlist_11), agg_panel3_shortlist_11[es_oso] = 1)
RETURN
CandAnc - OsoAnc
'@
        FormatString = @'
+0.0;-0.0;0.0
'@
        DataCategory = ''
        DisplayFolder = @'
09. Panel 3 · Scouting H2H
'@
        Description = @'
Diferencia neta de Índice Ancla entre el candidato elegido y el Oso González.
'@
    },
    @{
        Name = @'
P3 KPI · Edad y Proyección
'@
        Expression = @'
VAR JugSel =
    IF(
        HASONEVALUE(agg_panel3_shortlist_11[jugador]),
        SELECTEDVALUE(agg_panel3_shortlist_11[jugador]),
        IF(
            CALCULATE(COUNTROWS(agg_panel3_shortlist_11), agg_panel3_shortlist_11[jugador] = "Fidel Ambríz") > 0,
            "Fidel Ambríz",
            CALCULATE(MIN(agg_panel3_shortlist_11[jugador]), agg_panel3_shortlist_11[es_oso] = 0)
        )
    )
VAR CandEdad = CALCULATE(MAX(agg_panel3_shortlist_11[edad]), REMOVEFILTERS(agg_panel3_shortlist_11), agg_panel3_shortlist_11[jugador] = JugSel)
VAR OsoEdad  = CALCULATE(MAX(agg_panel3_shortlist_11[edad]), REMOVEFILTERS(agg_panel3_shortlist_11), agg_panel3_shortlist_11[es_oso] = 1)
VAR Diff = CandEdad - OsoEdad
RETURN
FORMAT(CandEdad, "0") & " años (" & FORMAT(Diff, "+0;-0;0") & " vs Oso)"
'@
        FormatString = ''
        DataCategory = ''
        DisplayFolder = @'
09. Panel 3 · Scouting H2H
'@
        Description = @'
Edad actual del candidato y diferencia generacional respecto al Oso González (32 años).
'@
    },
    @{
        Name = @'
P3 KPI · Delta % Pase Largo (vs Oso)
'@
        Expression = @'
VAR JugSel =
    IF(
        HASONEVALUE(agg_panel3_shortlist_11[jugador]),
        SELECTEDVALUE(agg_panel3_shortlist_11[jugador]),
        IF(
            CALCULATE(COUNTROWS(agg_panel3_shortlist_11), agg_panel3_shortlist_11[jugador] = "Fidel Ambríz") > 0,
            "Fidel Ambríz",
            CALCULATE(MIN(agg_panel3_shortlist_11[jugador]), agg_panel3_shortlist_11[es_oso] = 0)
        )
    )
VAR CandLrg = CALCULATE(MAX(agg_panel3_shortlist_11[balones_largos_pct]), REMOVEFILTERS(agg_panel3_shortlist_11), agg_panel3_shortlist_11[jugador] = JugSel)
VAR OsoLrg  = CALCULATE(MAX(agg_panel3_shortlist_11[balones_largos_pct]), REMOVEFILTERS(agg_panel3_shortlist_11), agg_panel3_shortlist_11[es_oso] = 1)
RETURN
DIVIDE(CandLrg - OsoLrg, 100, BLANK())
'@
        FormatString = @'
+0.0%;-0.0%;0.0%
'@
        DataCategory = ''
        DisplayFolder = @'
09. Panel 3 · Scouting H2H
'@
        Description = @'
Mejora o caída porcentual en precisión de balón largo respecto al punto débil del Oso (47.0%).
'@
    },
    @{
        Name = @'
P3 Radar · Oso González
'@
        Expression = @'
IF(
    HASONEVALUE(fact_panel3_radar_11[eje_radar]),
    VAR EjeSel = SELECTEDVALUE(fact_panel3_radar_11[eje_radar])
    RETURN
    CALCULATE(
        AVERAGE(fact_panel3_radar_11[percentil_0_100]),
        ALL(fact_panel3_radar_11),
        fact_panel3_radar_11[eje_radar] = EjeSel,
        fact_panel3_radar_11[player_id] = "430764"
    ),
    CALCULATE(
        AVERAGE(fact_panel3_radar_11[percentil_0_100]),
        ALL(fact_panel3_radar_11),
        fact_panel3_radar_11[player_id] = "430764"
    )
)
'@
        FormatString = @'
0.0
'@
        DataCategory = ''
        DisplayFolder = @'
09. Panel 3 · Scouting H2H
'@
        Description = @'
Serie fija del Oso González (percentil 0–100) en los 8 ejes del Radar del Panel 3.
'@
    },
    @{
        Name = @'
P3 Radar · Candidato Elegido
'@
        Expression = @'
VAR JugSel =
    IF(
        HASONEVALUE(agg_panel3_shortlist_11[jugador]),
        SELECTEDVALUE(agg_panel3_shortlist_11[jugador]),
        IF(
            CALCULATE(COUNTROWS(agg_panel3_shortlist_11), agg_panel3_shortlist_11[jugador] = "Fidel Ambríz") > 0,
            "Fidel Ambríz",
            CALCULATE(MIN(agg_panel3_shortlist_11[jugador]), agg_panel3_shortlist_11[es_oso] = 0)
        )
    )
RETURN
IF(
    HASONEVALUE(fact_panel3_radar_11[eje_radar]),
    VAR EjeSel = SELECTEDVALUE(fact_panel3_radar_11[eje_radar])
    RETURN
    CALCULATE(
        AVERAGE(fact_panel3_radar_11[percentil_0_100]),
        ALL(fact_panel3_radar_11),
        fact_panel3_radar_11[eje_radar] = EjeSel,
        fact_panel3_radar_11[jugador] = JugSel
    ),
    CALCULATE(
        AVERAGE(fact_panel3_radar_11[percentil_0_100]),
        ALL(fact_panel3_radar_11),
        fact_panel3_radar_11[jugador] = JugSel
    )
)
'@
        FormatString = @'
0.0
'@
        DataCategory = ''
        DisplayFolder = @'
09. Panel 3 · Scouting H2H
'@
        Description = @'
Serie dinámica del candidato elegido (incluye Liga MX, Cantera Chivas y Expansión MX) en el Radar del Panel 3.
'@
    },
    @{
        Name = @'
P3 Radar · Mediana Top 50 Liga MX
'@
        Expression = @'
IF(
    HASONEVALUE(fact_panel3_radar_11[eje_radar]),
    VAR EjeSel = SELECTEDVALUE(fact_panel3_radar_11[eje_radar])
    RETURN
    CALCULATE(
        AVERAGE(fact_panel3_radar_11[percentil_0_100]),
        ALL(fact_panel3_radar_11),
        fact_panel3_radar_11[eje_radar] = EjeSel,
        fact_panel3_radar_11[player_id] = "0"
    ),
    CALCULATE(
        AVERAGE(fact_panel3_radar_11[percentil_0_100]),
        ALL(fact_panel3_radar_11),
        fact_panel3_radar_11[player_id] = "0"
    )
)
'@
        FormatString = @'
0.0
'@
        DataCategory = ''
        DisplayFolder = @'
09. Panel 3 · Scouting H2H
'@
        Description = @'
Serie de referencia Mediana Top 50 Liga MX en el Radar del Panel 3.
'@
    },
    @{
        Name = @'
P3 Radar · Subtitulo H2H
'@
        Expression = @'
VAR JugSel =
    IF(
        HASONEVALUE(agg_panel3_shortlist_11[jugador]),
        SELECTEDVALUE(agg_panel3_shortlist_11[jugador]),
        IF(
            CALCULATE(COUNTROWS(agg_panel3_shortlist_11), agg_panel3_shortlist_11[jugador] = "Fidel Ambríz") > 0,
            "Fidel Ambríz",
            CALCULATE(MIN(agg_panel3_shortlist_11[jugador]), agg_panel3_shortlist_11[es_oso] = 0)
        )
    )
RETURN
"Oso González vs. " & JugSel & " · Percentil 0–100 (Ref. Liga MX)"
'@
        FormatString = ''
        DataCategory = ''
        DisplayFolder = @'
09. Panel 3 · Scouting H2H
'@
        Description = @'
Subtítulo dinámico para el Radar H2H del Panel 3.
'@
    },
    @{
        Name = @'
P3 Delta Percentil (Candidato vs Oso)
'@
        Expression = @'
VAR Cand = [P3 Radar · Candidato Elegido]
VAR Oso  = [P3 Radar · Oso González]
RETURN
IF(NOT(ISBLANK(Cand)) && NOT(ISBLANK(Oso)), Cand - Oso, BLANK())
'@
        FormatString = @'
+0.0;-0.0;0.0
'@
        DataCategory = ''
        DisplayFolder = @'
09. Panel 3 · Scouting H2H
'@
        Description = @'
Diferencia en puntos percentiles por eje entre el candidato elegido y el Oso González (barras divergentes).
'@
    },
    @{
        Name = @'
P3 Color Barra Divergente
'@
        Expression = @'
IF([P3 Delta Percentil (Candidato vs Oso)] >= 0, "#00205B", "#C8102E")
'@
        FormatString = ''
        DataCategory = ''
        DisplayFolder = @'
09. Panel 3 · Scouting H2H
'@
        Description = @'
Color condicional fx: Azul Marino (#00205B) cuando el candidato supera al Oso; Rojo (#C8102E) cuando domina el Oso.
'@
    },
    @{
        Name = @'
P3 Cuadrante · Trabajo Físico
'@
        Expression = @'
VAR JugPunto = SELECTEDVALUE(fact_panel3_radar_11[jugador])
RETURN
IF(
    JugPunto = "Mediana Top 50 Liga MX" || ISBLANK(JugPunto),
    BLANK(),
    CALCULATE(
        MAX(agg_panel3_shortlist_11[score_trabajo_fisico]),
        REMOVEFILTERS(agg_panel3_shortlist_11),
        agg_panel3_shortlist_11[jugador] = JugPunto
    )
)
'@
        FormatString = @'
0.0
'@
        DataCategory = ''
        DisplayFolder = @'
09. Panel 3 · Scouting H2H
'@
        Description = @'
Eje Y del cuadrante del Panel 3 sobre fact_panel3_radar_11[jugador] (mantiene visibles todos los puntos al filtrar el selector).
'@
    },
    @{
        Name = @'
P3 Cuadrante · Equilibrio Pase
'@
        Expression = @'
VAR JugPunto = SELECTEDVALUE(fact_panel3_radar_11[jugador])
RETURN
IF(
    JugPunto = "Mediana Top 50 Liga MX" || ISBLANK(JugPunto),
    BLANK(),
    CALCULATE(
        MAX(agg_panel3_shortlist_11[score_equilibrio_pase]),
        REMOVEFILTERS(agg_panel3_shortlist_11),
        agg_panel3_shortlist_11[jugador] = JugPunto
    )
)
'@
        FormatString = @'
0.0
'@
        DataCategory = ''
        DisplayFolder = @'
09. Panel 3 · Scouting H2H
'@
        Description = @'
Eje X del cuadrante del Panel 3 sobre fact_panel3_radar_11[jugador] (mantiene visibles todos los puntos al filtrar el selector).
'@
    },
    @{
        Name = @'
P3 Color Punto Cuadrante
'@
        Expression = @'
VAR JugPunto = SELECTEDVALUE(fact_panel3_radar_11[jugador])
VAR JugSel =
    IF(
        HASONEVALUE(agg_panel3_shortlist_11[jugador]),
        SELECTEDVALUE(agg_panel3_shortlist_11[jugador]),
        IF(
            CALCULATE(COUNTROWS(agg_panel3_shortlist_11), agg_panel3_shortlist_11[jugador] = "Fidel Ambríz") > 0,
            "Fidel Ambríz",
            CALCULATE(MIN(agg_panel3_shortlist_11[jugador]), agg_panel3_shortlist_11[es_oso] = 0)
        )
    )
VAR EsSub23 = CALCULATE(MAX(agg_panel3_shortlist_11[es_sub23]), REMOVEFILTERS(agg_panel3_shortlist_11), agg_panel3_shortlist_11[jugador] = JugPunto)
RETURN
SWITCH(
    TRUE(),
    JugPunto = "Fernando ""Oso"" González", "#C8102E",
    JugPunto = JugSel, "#D97706",
    EsSub23 = 1, "#00205B",
    "#94A3B8"
)
'@
        FormatString = ''
        DataCategory = ''
        DisplayFolder = @'
09. Panel 3 · Scouting H2H
'@
        Description = @'
Resalta al Oso en Rojo (#C8102E), al Candidato Elegido en Dorado (#D97706), Sub-23 en Azul (#00205B) y resto en Gris (#94A3B8).
'@
    },
    @{
        Name = @'
P3 Tamaño Punto Cuadrante
'@
        Expression = @'
VAR JugPunto = SELECTEDVALUE(fact_panel3_radar_11[jugador])
VAR JugSel =
    IF(
        HASONEVALUE(agg_panel3_shortlist_11[jugador]),
        SELECTEDVALUE(agg_panel3_shortlist_11[jugador]),
        IF(
            CALCULATE(COUNTROWS(agg_panel3_shortlist_11), agg_panel3_shortlist_11[jugador] = "Fidel Ambríz") > 0,
            "Fidel Ambríz",
            CALCULATE(MIN(agg_panel3_shortlist_11[jugador]), agg_panel3_shortlist_11[es_oso] = 0)
        )
    )
RETURN
IF(JugPunto = "Fernando ""Oso"" González" || JugPunto = JugSel, 22, 9)
'@
        FormatString = @'
0
'@
        DataCategory = ''
        DisplayFolder = @'
09. Panel 3 · Scouting H2H
'@
        Description = @'
Dimensiona más grandes al Oso y al Candidato Elegido frente al resto del grupo en el cuadrante.
'@
    }
)

$binDir = Find-PowerBiBinDir
Write-Host "Binarios Power BI: $binDir" -ForegroundColor Cyan
[System.Reflection.Assembly]::LoadFrom((Join-Path $binDir 'Microsoft.PowerBI.Tabular.dll')) | Out-Null
[System.Reflection.Assembly]::LoadFrom((Join-Path $binDir 'Microsoft.PowerBI.AdomdClient.dll')) | Out-Null

$port = Find-PowerBiPort
Write-Host "Power BI Desktop conectado en localhost:$port" -ForegroundColor Cyan

$srv = New-Object Microsoft.AnalysisServices.Tabular.Server
$srv.Connect("localhost:$port")
try {
    $m = $srv.Databases[0].Model

    # 1. Upsert tablas calculadas del Panel 3 (agg_panel3_shortlist_11 y fact_panel3_radar_11)
    foreach ($tSpec in @(
        @{ Name = 'agg_panel3_shortlist_11'; Part = 'Partition_Panel3_Shortlist'; Expr = $daxShortlistTable; Desc = 'Shortlist unificado Panel 3: Oso González + 11 candidatos elegibles (Liga MX, Cantera Chivas y Expansión MX) con retratos locales.' },
        @{ Name = 'fact_panel3_radar_11'; Part = 'Partition_Panel3_Radar'; Expr = $daxRadarTable; Desc = 'Radar de 8 ejes (0-100 vs Liga MX Era Milito) para Oso González, Mediana Top 50 y los 11 candidatos del Panel 3.' }
    )) {
        $tblObj = $m.Tables.Find($tSpec.Name)
        if ($null -eq $tblObj) {
            $tblObj = New-Object Microsoft.AnalysisServices.Tabular.Table
            $tblObj.Name = $tSpec.Name
            $tblObj.Description = $tSpec.Desc
            $partObj = New-Object Microsoft.AnalysisServices.Tabular.Partition
            $partObj.Name = $tSpec.Part
            $partObj.Mode = [Microsoft.AnalysisServices.Tabular.ModeType]::Import
            $srcObj = New-Object Microsoft.AnalysisServices.Tabular.CalculatedPartitionSource
            $srcObj.Expression = $tSpec.Expr
            $partObj.Source = $srcObj
            $tblObj.Partitions.Add($partObj)
            $m.Tables.Add($tblObj)
            Write-Host "  [+] Tabla creada: $($tSpec.Name)"
        } else {
            $srcObj = $tblObj.Partitions[0].Source
            if ($srcObj -is [Microsoft.AnalysisServices.Tabular.CalculatedPartitionSource]) {
                $srcObj.Expression = $tSpec.Expr
                Write-Host "  [~] Tabla calculada actualizada: $($tSpec.Name)"
            } else {
                Write-Host "  [=] Tabla ya existente (Import): $($tSpec.Name)"
            }
        }
    }

    $m.RequestRefresh([Microsoft.AnalysisServices.Tabular.RefreshType]::Calculate)
    $m.SaveChanges() | Out-Null

    # Metadatos limpios de columnas (ImageUrl en foto_base64, SortByColumn en eje_radar, sin agregación accidental)
    $tblS = $m.Tables.Find('agg_panel3_shortlist_11')
    $colFoto = $tblS.Columns.Find('foto_base64')
    if ($null -ne $colFoto) { $colFoto.DataCategory = 'ImageUrl' }
    foreach ($cName in @('es_oso', 'edad', 'es_sub23', 'minutos')) {
        $cObj = $tblS.Columns.Find($cName)
        if ($null -ne $cObj) { $cObj.SummarizeBy = [Microsoft.AnalysisServices.Tabular.AggregateFunction]::None }
    }

    $tblR = $m.Tables.Find('fact_panel3_radar_11')
    $colOrd = $tblR.Columns.Find('orden_eje')
    $colEje = $tblR.Columns.Find('eje_radar')
    if ($null -ne $colOrd) { $colOrd.SummarizeBy = [Microsoft.AnalysisServices.Tabular.AggregateFunction]::None }
    if ($null -ne $colEje -and $null -ne $colOrd) { $colEje.SortByColumn = $colOrd }

    # 2. Upsert de 18 medidas del Panel 3 en _Medidas_DAX
    $tblMed = $m.Tables.Find('_Medidas_DAX')
    if ($null -eq $tblMed) {
        throw 'No se encontró la tabla _Medidas_DAX en el modelo abierto.'
    }

    foreach ($item in $medidas) {
        foreach ($otherTbl in @($m.Tables)) {
            if ($otherTbl.Name -ne '_Medidas_DAX') {
                $dup = $otherTbl.Measures.Find($item.Name)
                if ($null -ne $dup) { $otherTbl.Measures.Remove($dup) | Out-Null }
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
        if ($item.DataCategory -ne '') { $ms.DataCategory = $item.DataCategory }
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

Write-Host "`n--- Verificación DAX en vivo Panel 3 (ADOMD) ---" -ForegroundColor Cyan
$conn = New-Object Microsoft.AnalysisServices.AdomdClient.AdomdConnection("Data Source=localhost:$port")
$conn.Open()
try {
    $daxTest = @'
EVALUATE
UNION(
    ROW("Candidato", "Fidel Ambríz", "Sim", [P3 KPI · % Similitud con Oso], "DeltaAncla", [P3 KPI · Delta Índice Ancla (vs Oso)], "EdadTxt", [P3 KPI · Edad y Proyección], "DeltaLargo", [P3 KPI · Delta % Pase Largo (vs Oso)], "FotoLen", LEN([P3 Foto Candidato])),
    ROW("Candidato", "César Garza", "Sim", CALCULATE([P3 KPI · % Similitud con Oso], agg_panel3_shortlist_11[jugador] = "César Garza"), "DeltaAncla", CALCULATE([P3 KPI · Delta Índice Ancla (vs Oso)], agg_panel3_shortlist_11[jugador] = "César Garza"), "EdadTxt", CALCULATE([P3 KPI · Edad y Proyección], agg_panel3_shortlist_11[jugador] = "César Garza"), "DeltaLargo", CALCULATE([P3 KPI · Delta % Pase Largo (vs Oso)], agg_panel3_shortlist_11[jugador] = "César Garza"), "FotoLen", CALCULATE(LEN([P3 Foto Candidato]), agg_panel3_shortlist_11[jugador] = "César Garza")),
    ROW("Candidato", "Samir Inda", "Sim", CALCULATE([P3 KPI · % Similitud con Oso], agg_panel3_shortlist_11[jugador] = "Samir Inda"), "DeltaAncla", CALCULATE([P3 KPI · Delta Índice Ancla (vs Oso)], agg_panel3_shortlist_11[jugador] = "Samir Inda"), "EdadTxt", CALCULATE([P3 KPI · Edad y Proyección], agg_panel3_shortlist_11[jugador] = "Samir Inda"), "DeltaLargo", CALCULATE([P3 KPI · Delta % Pase Largo (vs Oso)], agg_panel3_shortlist_11[jugador] = "Samir Inda"), "FotoLen", CALCULATE(LEN([P3 Foto Candidato]), agg_panel3_shortlist_11[jugador] = "Samir Inda")),
    ROW("Candidato", "Saúl Zamora", "Sim", CALCULATE([P3 KPI · % Similitud con Oso], agg_panel3_shortlist_11[jugador] = "Saúl Zamora"), "DeltaAncla", CALCULATE([P3 KPI · Delta Índice Ancla (vs Oso)], agg_panel3_shortlist_11[jugador] = "Saúl Zamora"), "EdadTxt", CALCULATE([P3 KPI · Edad y Proyección], agg_panel3_shortlist_11[jugador] = "Saúl Zamora"), "DeltaLargo", CALCULATE([P3 KPI · Delta % Pase Largo (vs Oso)], agg_panel3_shortlist_11[jugador] = "Saúl Zamora"), "FotoLen", CALCULATE(LEN([P3 Foto Candidato]), agg_panel3_shortlist_11[jugador] = "Saúl Zamora")),
    ROW("Candidato", "Germán Padilla", "Sim", CALCULATE([P3 KPI · % Similitud con Oso], agg_panel3_shortlist_11[jugador] = "Germán Padilla"), "DeltaAncla", CALCULATE([P3 KPI · Delta Índice Ancla (vs Oso)], agg_panel3_shortlist_11[jugador] = "Germán Padilla"), "EdadTxt", CALCULATE([P3 KPI · Edad y Proyección], agg_panel3_shortlist_11[jugador] = "Germán Padilla"), "DeltaLargo", CALCULATE([P3 KPI · Delta % Pase Largo (vs Oso)], agg_panel3_shortlist_11[jugador] = "Germán Padilla"), "FotoLen", CALCULATE(LEN([P3 Foto Candidato]), agg_panel3_shortlist_11[jugador] = "Germán Padilla"))
)
'@
    $cmd = $conn.CreateCommand()
    $cmd.CommandText = $daxTest
    $rd = $cmd.ExecuteReader()
    while ($rd.Read()) {
        $sim = [math]::Round([double]$rd.GetValue(1) * 100, 1)
        $da = [math]::Round([double]$rd.GetValue(2), 1)
        $dl = [math]::Round([double]$rd.GetValue(4) * 100, 1)
        Write-Host ("  {0,-16} | Sim={1:0.0}% | dAncla={2:+0.0;-0.0;0.0} | {3} | dLargo={4:+0.0;-0.0;0.0}% | FotoChars={5}" -f $rd.GetValue(0), $sim, $da, $rd.GetValue(3), $dl, $rd.GetValue(5))
    }
    $rd.Close()
} finally {
    if ($conn.State -eq 'Open') { $conn.Close() }
}

Write-Host "`nOK: 2 tablas Panel 3 (12+102 filas), 11 fotos comprimidas locales y 18 medidas DAX sincronizadas. Guarda (Ctrl + S) en Power BI Desktop." -ForegroundColor Green
