"""
Servidor MCP (Model Context Protocol, JSON-RPC 2.0 sobre Stdio) para conectar
Google Antigravity directamente con Power BI Desktop (motor Tabular `msmdsrv.exe`)
y con el modelo semántico `.pbip` (`model.bim`) mediante los ensamblados oficiales
`Microsoft.PowerBI.Tabular.dll` y `Microsoft.PowerBI.AdomdClient.dll`.
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any

import psutil

BASE_DIR = Path(__file__).resolve().parents[1]
DEFAULT_MODEL_BIM = BASE_DIR / "powerbi" / "oso_milito_report.SemanticModel" / "model.bim"

PBI_BIN_CANDIDATES = [
    r"C:\Program Files\Microsoft Power BI Desktop\bin",
    r"C:\Program Files (x86)\Microsoft Power BI Desktop\bin",
]


def localizar_binarios_powerbi() -> Path:
    """Encuentra el directorio `bin` con las DLLs oficiales de Power BI Desktop."""
    for ruta in PBI_BIN_CANDIDATES:
        p = Path(ruta)
        if (p / "Microsoft.PowerBI.Tabular.dll").exists():
            return p

    for p_str in glob.glob(r"C:\Program Files\WindowsApps\Microsoft.MicrosoftPowerBIDesktop*\bin"):
        p = Path(p_str)
        if (p / "Microsoft.PowerBI.Tabular.dll").exists():
            return p

    res = subprocess.run(
        ["powershell", "-NoProfile", "-Command", "(Get-AppxPackage *PowerBIDesktop*).InstallLocation"],
        capture_output=True,
        text=True,
        timeout=10,
    )
    loc = res.stdout.strip()
    if loc and (Path(loc) / "bin" / "Microsoft.PowerBI.Tabular.dll").exists():
        return Path(loc) / "bin"

    raise FileNotFoundError("No se encontró la instalación local de Microsoft Power BI Desktop.")


def detectar_instancias_powerbi() -> dict[str, Any]:
    """Detecta procesos `msmdsrv.exe` de Power BI Desktop y su puerto TCP local."""
    instancias: list[dict[str, Any]] = []

    for proc in psutil.process_iter(["pid", "name", "ppid"]):
        nombre = (proc.info.get("name") or "").lower()
        if "msmdsrv" not in nombre:
            continue
        puertos: list[int] = []
        try:
            for conn in proc.net_connections(kind="tcp"):
                if conn.status == psutil.CONN_LISTEN and conn.laddr:
                    puertos.append(int(conn.laddr.port))
        except Exception:
            pass
        instancias.append(
            {
                "pid_msmdsrv": proc.info["pid"],
                "ppid": proc.info["ppid"],
                "puertos_tcp": sorted(set(puertos)),
            }
        )

    # Respaldo mediante archivos `msmdsrv.port.txt` de Store/Desktop workspaces
    patrones_port = [
        os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\Power BI Desktop Store App\AnalysisServicesWorkspaces\*\Data\msmdsrv.port.txt"),
        os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\Power BI Desktop\AnalysisServicesWorkspaces\*\Data\msmdsrv.port.txt"),
    ]
    puertos_archivo: list[int] = []
    for pat in patrones_port:
        for fp in glob.glob(pat):
            try:
                raw = Path(fp).read_bytes().decode("utf-16-le", errors="ignore").strip("\x00 \r\n")
                if raw.isdigit():
                    puertos_archivo.append(int(raw))
            except Exception:
                pass

    return {
        "powerbi_abierto": bool(instancias),
        "instancias_activas": instancias,
        "puertos_workspace_detectados": sorted(set(puertos_archivo)),
        "modelo_pbip_en_disco": str(DEFAULT_MODEL_BIM),
        "modelo_pbip_existe": DEFAULT_MODEL_BIM.exists(),
    }


def _resolver_puerto_activo(puerto_solicitado: int | None) -> int | None:
    """Devuelve el puerto explícito o el primer puerto activo de Power BI Desktop."""
    if puerto_solicitado:
        return int(puerto_solicitado)
    info = detectar_instancias_powerbi()
    for inst in info["instancias_activas"]:
        if inst["puertos_tcp"]:
            return inst["puertos_tcp"][0]
    if info["puertos_workspace_detectados"]:
        return info["puertos_workspace_detectados"][0]
    return None


def _ejecutar_powershell_tabular(script_ps: str) -> dict[str, Any]:
    """Ejecuta un bloque PowerShell con TOM/ADOMD cargados vía archivo temporal y retorna JSON."""
    import tempfile

    bin_dir = str(localizar_binarios_powerbi())
    encabezado = f"""
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$ErrorActionPreference = 'Stop'
$bin = '{bin_dir}'
[System.Reflection.Assembly]::LoadFrom((Join-Path $bin 'Microsoft.PowerBI.Tabular.dll')) | Out-Null
[System.Reflection.Assembly]::LoadFrom((Join-Path $bin 'Microsoft.PowerBI.AdomdClient.dll')) | Out-Null
"""
    tmp_path: str | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".ps1", encoding="utf-8-sig", delete=False
        ) as f:
            f.write(encabezado + "\n" + script_ps)
            tmp_path = f.name
        res = subprocess.run(
            ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", tmp_path],
            capture_output=True,
            encoding="utf-8",
            errors="replace",
            timeout=45,
        )
    finally:
        if tmp_path:
            Path(tmp_path).unlink(missing_ok=True)
    stdout = (res.stdout or "").strip()
    stderr = (res.stderr or "").strip()
    if res.returncode != 0:
        raise RuntimeError(stderr or stdout or f"Exit code {res.returncode}")
    return json.loads(stdout) if stdout else {}


def listar_tablas_y_medidas(port: int | None = None, model_bim_path: str | None = None) -> dict[str, Any]:
    """Inspecciona tablas, relaciones y medidas DAX en Power BI vivo o en `model.bim`."""
    puerto = _resolver_puerto_activo(port)
    if puerto:
        ps = f"""
$srv = New-Object Microsoft.AnalysisServices.Tabular.Server
$srv.Connect('localhost:{puerto}')
$db = $srv.Databases[0]
$m = $db.Model
$tablas = @($m.Tables | Where-Object {{ $_.Name -notlike 'LocalDateTable_*' -and $_.Name -notlike 'DateTableTemplate_*' }} | ForEach-Object {{
    [ordered]@{{
        nombre = $_.Name
        columnas = $_.Columns.Count
        medidas = @($_.Measures | ForEach-Object {{ [ordered]@{{ nombre = $_.Name; carpeta = $_.DisplayFolder; formato = $_.FormatString }} }})
    }}
}})
$rels = @($m.Relationships | Where-Object {{ $_.FromTable -ne $null -and $_.ToTable -ne $null -and $_.ToTable.Name -notlike 'LocalDateTable_*' }} | ForEach-Object {{
    [ordered]@{{ from = "$($_.FromTable.Name).$($_.FromColumn.Name)"; to = "$($_.ToTable.Name).$($_.ToColumn.Name)"; activa = $_.IsActive }}
}})
$srv.Disconnect()
[ordered]@{{ fuente = 'PowerBI Desktop (localhost:{puerto})'; tablas = $tablas; relaciones = $rels }} | ConvertTo-Json -Depth 6
"""
        return _ejecutar_powershell_tabular(ps)

    ruta_bim = Path(model_bim_path) if model_bim_path else DEFAULT_MODEL_BIM
    if not ruta_bim.exists():
        raise FileNotFoundError(f"No existe {ruta_bim} ni hay una instancia abierta de Power BI Desktop.")
    datos = json.loads(ruta_bim.read_text(encoding="utf-8"))
    modelo = datos.get("model", {})
    tablas = [
        {
            "nombre": t["name"],
            "columnas": len(t.get("columns", [])),
            "medidas": [
                {
                    "nombre": m["name"],
                    "carpeta": m.get("displayFolder", ""),
                    "formato": m.get("formatString", ""),
                }
                for m in t.get("measures", [])
            ],
        }
        for t in modelo.get("tables", [])
    ]
    rels = [
        {
            "from": f"{r['fromTable']}.{r['fromColumn']}",
            "to": f"{r['toTable']}.{r['toColumn']}",
            "activa": r.get("isActive", True),
        }
        for r in modelo.get("relationships", [])
    ]
    return {"fuente": f"Archivo PBIP ({ruta_bim})", "tablas": tablas, "relaciones": rels}


def ejecutar_consulta_dax(dax_query: str, port: int | None = None) -> dict[str, Any]:
    """Ejecuta una consulta DAX (`EVALUATE ...`) contra Power BI Desktop en vivo."""
    puerto = _resolver_puerto_activo(port)
    if not puerto:
        raise RuntimeError(
            "No se detectó Power BI Desktop abierto. Abre `oso_milito_report.pbip` en Power BI Desktop primero."
        )
    dax_escaped = dax_query.replace("'", "''")
    ps = f"""
$conn = New-Object Microsoft.AnalysisServices.AdomdClient.AdomdConnection('Data Source=localhost:{puerto}')
$conn.Open()
$cmd = $conn.CreateCommand()
$cmd.CommandText = '{dax_escaped}'
$reader = $cmd.ExecuteReader()
$rows = @()
while ($reader.Read()) {{
    $row = [ordered]@{{}}
    for ($i = 0; $i -lt $reader.FieldCount; $i++) {{
        $row[$reader.GetName($i)] = $reader.GetValue($i)
    }}
    $rows += $row
    if ($rows.Count -ge 200) {{ break }}
}}
$reader.Close()
$conn.Close()
[ordered]@{{ puerto = {puerto}; filas = $rows.Count; datos = $rows }} | ConvertTo-Json -Depth 5
"""
    return _ejecutar_powershell_tabular(ps)


def upsert_medida_dax(
    table_name: str,
    measure_name: str,
    expression: str,
    format_string: str = "",
    display_folder: str = "",
    description: str = "",
    port: int | None = None,
) -> dict[str, Any]:
    """Inserta o actualiza una medida DAX en `model.bim` y en Power BI Desktop si está abierto."""
    ruta_bim = DEFAULT_MODEL_BIM
    actualizado_archivo = False
    if ruta_bim.exists():
        bim = json.loads(ruta_bim.read_text(encoding="utf-8"))
        for t in bim.get("model", {}).get("tables", []):
            if t["name"] == table_name:
                medidas = t.setdefault("measures", [])
                existente = next((m for m in medidas if m["name"] == measure_name), None)
                nueva = {
                    "name": measure_name,
                    "expression": expression,
                    **({"formatString": format_string} if format_string else {}),
                    **({"displayFolder": display_folder} if display_folder else {}),
                    **({"description": description} if description else {}),
                }
                if existente:
                    existente.clear()
                    existente.update(nueva)
                else:
                    medidas.append(nueva)
                actualizado_archivo = True
                break
        if actualizado_archivo:
            ruta_bim.write_text(json.dumps(bim, ensure_ascii=False, indent=2), encoding="utf-8")

    puerto = _resolver_puerto_activo(port)
    actualizado_vivo = False
    if puerto:
        t_esc = table_name.replace("'", "''")
        m_esc = measure_name.replace("'", "''")
        e_esc = expression.replace("'", "''")
        f_esc = format_string.replace("'", "''")
        d_esc = display_folder.replace("'", "''")
        desc_esc = description.replace("'", "''")
        ps = f"""
$srv = New-Object Microsoft.AnalysisServices.Tabular.Server
$srv.Connect('localhost:{puerto}')
$m = $srv.Databases[0].Model
$tbl = $m.Tables.Find('{t_esc}')
if ($null -eq $tbl -and '{t_esc}' -eq '_Medidas_DAX') {{
    $tbl = New-Object Microsoft.AnalysisServices.Tabular.Table
    $tbl.Name = '_Medidas_DAX'
    $tbl.Description = 'Tabla dedicada exclusivamente a medidas DAX del proyecto Oso González.'
    $part = New-Object Microsoft.AnalysisServices.Tabular.Partition
    $part.Name = 'Partition_Medidas_DAX'
    $part.Mode = [Microsoft.AnalysisServices.Tabular.ModeType]::Import
    $src = New-Object Microsoft.AnalysisServices.Tabular.CalculatedPartitionSource
    $src.Expression = '{{1}}'
    $part.Source = $src
    $tbl.Partitions.Add($part)
    $m.Tables.Add($tbl)
    $m.SaveChanges() | Out-Null
    $tbl = $m.Tables.Find('_Medidas_DAX')
}}
if ($null -eq $tbl) {{ throw 'Tabla no encontrada en Power BI Desktop: {t_esc}' }}
foreach ($c in $tbl.Columns) {{
    if ('{t_esc}' -eq '_Medidas_DAX') {{ $c.IsHidden = $true }}
}}
foreach ($otherTbl in $m.Tables) {{
    if ($otherTbl.Name -ne '{t_esc}') {{
        $dup = $otherTbl.Measures.Find('{m_esc}')
        if ($null -ne $dup) {{ $otherTbl.Measures.Remove($dup) | Out-Null }}
    }}
}}
$ms = $tbl.Measures.Find('{m_esc}')
if ($null -eq $ms) {{
    $ms = New-Object Microsoft.AnalysisServices.Tabular.Measure
    $ms.Name = '{m_esc}'
    $tbl.Measures.Add($ms)
}}
$ms.Expression = '{e_esc}'
if ('{f_esc}' -ne '') {{ $ms.FormatString = '{f_esc}' }}
if ('{d_esc}' -ne '') {{ $ms.DisplayFolder = '{d_esc}' }}
if ('{desc_esc}' -ne '') {{ $ms.Description = '{desc_esc}' }}
$m.SaveChanges() | Out-Null
$srv.Disconnect()
[ordered]@{{ ok = $true; puerto = {puerto}; medida = '{m_esc}' }} | ConvertTo-Json
"""
        _ejecutar_powershell_tabular(ps)
        actualizado_vivo = True

    return {
        "tabla": table_name,
        "medida": measure_name,
        "actualizado_en_model_bim": actualizado_archivo,
        "actualizado_en_powerbi_vivo": actualizado_vivo,
        "puerto": puerto,
    }


def sincronizar_todas_las_medidas(port: int | None = None) -> dict[str, Any]:
    """Sincroniza todas las medidas DAX desde `model.bim` hacia `_Medidas_DAX` en Power BI vivo."""
    puerto = _resolver_puerto_activo(port)
    if not puerto:
        raise RuntimeError("No hay instancia abierta de Power BI Desktop para sincronizar en vivo.")
    if not DEFAULT_MODEL_BIM.exists():
        raise FileNotFoundError(f"No se encontró {DEFAULT_MODEL_BIM}")

    bim = json.loads(DEFAULT_MODEL_BIM.read_text(encoding="utf-8"))
    medidas_plan: list[dict[str, str]] = []
    for t in bim.get("model", {}).get("tables", []):
        for m in t.get("measures", []):
            expr = "\n".join(m["expression"]) if isinstance(m["expression"], list) else m["expression"]
            medidas_plan.append(
                {
                    "name": m["name"],
                    "expression": expr,
                    "formatString": m.get("formatString", ""),
                    "displayFolder": m.get("displayFolder", ""),
                    "description": m.get("description", ""),
                    "dataCategory": m.get("dataCategory", ""),
                }
            )

    bloques_ps: list[str] = []
    for item in medidas_plan:
        m_esc = item["name"].replace("'", "''")
        e_esc = item["expression"].replace("'", "''")
        f_esc = item["formatString"].replace("'", "''")
        d_esc = item["displayFolder"].replace("'", "''")
        desc_esc = item["description"].replace("'", "''")
        dc_esc = item["dataCategory"].replace("'", "''")
        bloques_ps.append(
            f"""
$ms = $tbl.Measures.Find('{m_esc}')
if ($null -eq $ms) {{
    $ms = New-Object Microsoft.AnalysisServices.Tabular.Measure
    $ms.Name = '{m_esc}'
    $tbl.Measures.Add($ms)
}}
$ms.Expression = '{e_esc}'
if ('{f_esc}' -ne '') {{ $ms.FormatString = '{f_esc}' }}
if ('{d_esc}' -ne '') {{ $ms.DisplayFolder = '{d_esc}' }}
if ('{desc_esc}' -ne '') {{ $ms.Description = '{desc_esc}' }}
if ('{dc_esc}' -ne '') {{ $ms.DataCategory = '{dc_esc}' }}
"""
        )

    ps = f"""
$srv = New-Object Microsoft.AnalysisServices.Tabular.Server
$srv.Connect('localhost:{puerto}')
$m = $srv.Databases[0].Model
$tbl = $m.Tables.Find('_Medidas_DAX')
if ($null -eq $tbl) {{
    $tbl = New-Object Microsoft.AnalysisServices.Tabular.Table
    $tbl.Name = '_Medidas_DAX'
    $tbl.Description = 'Tabla dedicada exclusivamente a medidas DAX del proyecto Oso González.'
    $part = New-Object Microsoft.AnalysisServices.Tabular.Partition
    $part.Name = 'Partition_Medidas_DAX'
    $part.Mode = [Microsoft.AnalysisServices.Tabular.ModeType]::Import
    $src = New-Object Microsoft.AnalysisServices.Tabular.CalculatedPartitionSource
    $src.Expression = '{{1}}'
    $part.Source = $src
    $tbl.Partitions.Add($part)
    $m.Tables.Add($tbl)
    $m.SaveChanges() | Out-Null
    $tbl = $m.Tables.Find('_Medidas_DAX')
}}
foreach ($c in $tbl.Columns) {{
    $c.IsHidden = $true
}}
foreach ($otherTbl in @($m.Tables)) {{
    if ($otherTbl.Name -ne '_Medidas_DAX') {{
        foreach ($oldMs in @($otherTbl.Measures)) {{
            $otherTbl.Measures.Remove($oldMs) | Out-Null
        }}
    }}
}}
{''.join(bloques_ps)}
$m.SaveChanges() | Out-Null
$srv.Disconnect()
[ordered]@{{ puerto = {puerto}; tabla = '_Medidas_DAX'; medidas_sincronizadas = $tbl.Measures.Count; columnas_visibles = @($tbl.Columns | Where-Object {{ -not $_.IsHidden }}).Count }} | ConvertTo-Json
"""
    return _ejecutar_powershell_tabular(ps)


TOOLS_SPEC = [
    {
        "name": "detect_powerbi_instances",
        "description": "Detecta instancias abiertas de Power BI Desktop, su puerto Tabular local y el estado del proyecto PBIP.",
        "inputSchema": {"type": "object", "properties": {}, "required": []},
    },
    {
        "name": "list_model_tables_and_measures",
        "description": "Lista tablas, relaciones y medidas DAX de Power BI Desktop en vivo o del archivo model.bim.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "port": {"type": "integer", "description": "Puerto TCP opcional de Power BI Desktop."},
                "model_bim_path": {"type": "string", "description": "Ruta alternativa a model.bim."},
            },
        },
    },
    {
        "name": "execute_dax_query",
        "description": "Ejecuta una consulta DAX (EVALUATE ...) sobre Power BI Desktop abierto vía ADOMD.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "dax_query": {"type": "string", "description": "Consulta DAX iniciando con EVALUATE."},
                "port": {"type": "integer", "description": "Puerto TCP opcional de Power BI Desktop."},
            },
            "required": ["dax_query"],
        },
    },
    {
        "name": "upsert_dax_measure",
        "description": "Crea o actualiza una medida DAX en model.bim y en la sesión viva de Power BI Desktop.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "table_name": {"type": "string"},
                "measure_name": {"type": "string"},
                "expression": {"type": "string"},
                "format_string": {"type": "string"},
                "display_folder": {"type": "string"},
                "description": {"type": "string"},
                "port": {"type": "integer"},
            },
            "required": ["table_name", "measure_name", "expression"],
        },
    },
    {
        "name": "sync_all_oso_dax_measures",
        "description": "Sincroniza todas las medidas DAX de oso_milito_report.SemanticModel/model.bim hacia Power BI Desktop abierto.",
        "inputSchema": {
            "type": "object",
            "properties": {"port": {"type": "integer"}},
        },
    },
]


def manejar_peticion(req: dict[str, Any]) -> dict[str, Any] | None:
    """Procesa un mensaje JSON-RPC 2.0 del protocolo MCP."""
    req_id = req.get("id")
    metodo = req.get("method", "")
    params = req.get("params") or {}

    if metodo == "notifications/initialized" or req_id is None:
        return None

    try:
        if metodo == "initialize":
            resultado = {
                "protocolVersion": params.get("protocolVersion", "2024-11-05"),
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "powerbi-desktop-mcp", "version": "1.0.0"},
            }
        elif metodo == "ping":
            resultado = {}
        elif metodo == "tools/list":
            resultado = {"tools": TOOLS_SPEC}
        elif metodo == "tools/call":
            nombre = params.get("name")
            args = params.get("arguments") or {}
            if nombre == "detect_powerbi_instances":
                data = detectar_instancias_powerbi()
            elif nombre == "list_model_tables_and_measures":
                data = listar_tablas_y_medidas(args.get("port"), args.get("model_bim_path"))
            elif nombre == "execute_dax_query":
                data = ejecutar_consulta_dax(args["dax_query"], args.get("port"))
            elif nombre == "upsert_dax_measure":
                data = upsert_medida_dax(
                    table_name=args["table_name"],
                    measure_name=args["measure_name"],
                    expression=args["expression"],
                    format_string=args.get("format_string", ""),
                    display_folder=args.get("display_folder", ""),
                    description=args.get("description", ""),
                    port=args.get("port"),
                )
            elif nombre == "sync_all_oso_dax_measures":
                data = sincronizar_todas_las_medidas(args.get("port"))
            else:
                raise ValueError(f"Herramienta MCP desconocida: {nombre}")
            resultado = {"content": [{"type": "text", "text": json.dumps(data, ensure_ascii=False, indent=2)}]}
        else:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {"code": -32601, "message": f"Método no soportado: {metodo}"},
            }

        return {"jsonrpc": "2.0", "id": req_id, "result": resultado}
    except Exception as err:
        if metodo == "tools/call":
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": f"Error: {err}"}],
                    "isError": True,
                },
            }
        return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32000, "message": str(err)}}


def ejecutar_loop_stdio() -> None:
    """Lee mensajes MCP desde stdin (soporta JSON por línea y Content-Length)."""
    stdin_buf = sys.stdin.buffer
    stdout_buf = sys.stdout.buffer

    while True:
        linea = stdin_buf.readline()
        if not linea:
            break
        texto = linea.decode("utf-8", errors="replace").strip()
        if not texto:
            continue

        usar_content_length = False
        if texto.lower().startswith("content-length:"):
            usar_content_length = True
            longitud = int(texto.split(":", 1)[1].strip())
            while True:
                sep = stdin_buf.readline()
                if not sep or sep in (b"\r\n", b"\n"):
                    break
            cuerpo = stdin_buf.read(longitud).decode("utf-8")
        else:
            cuerpo = texto

        req = json.loads(cuerpo)
        resp = manejar_peticion(req)
        if resp is None:
            continue
        payload = json.dumps(resp, ensure_ascii=False).encode("utf-8")
        if usar_content_length:
            cabecera = f"Content-Length: {len(payload)}\r\n\r\n".encode("ascii")
            stdout_buf.write(cabecera + payload)
        else:
            stdout_buf.write(payload + b"\n")
        stdout_buf.flush()


def ejecutar_autoprueba() -> None:
    """Verifica el handshake JSON-RPC MCP y la disponibilidad de DLLs de Power BI."""
    bin_dir = localizar_binarios_powerbi()
    r_init = manejar_peticion({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})
    r_list = manejar_peticion({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
    r_det = manejar_peticion(
        {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "detect_powerbi_instances", "arguments": {}}}
    )
    print(f"Binarios Power BI Desktop localizados: {bin_dir}")
    print(f"Handshake MCP: {r_init['result']['serverInfo']}")
    print(f"Herramientas MCP registradas ({len(r_list['result']['tools'])}): {[t['name'] for t in r_list['result']['tools']]}")
    print("Resultado detect_powerbi_instances:")
    print(r_det["result"]["content"][0]["text"])


def main() -> None:
    parser = argparse.ArgumentParser(description="Servidor MCP local para Power BI Desktop.")
    parser.add_argument("--self-test", action="store_true", help="Ejecuta verificación local del servidor MCP.")
    args = parser.parse_args()
    if args.self_test:
        ejecutar_autoprueba()
    else:
        ejecutar_loop_stdio()


if __name__ == "__main__":
    main()
