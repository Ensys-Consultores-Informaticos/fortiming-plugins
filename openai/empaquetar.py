"""
Genera el zip del plugin de ForTiming para el portal de OpenAI (ChatGPT y Codex).

Reúne en un solo paquete, sin tocar la carpeta del plugin de Claude:
- plugin.json         <- openai/plugin.json (manifiesto portable con extensions.com.openai:
                         ficha, casos de prueba y notas de versión)
- mcp.json            <- openai/mcp.json (el servidor MCP con OAuth por CIMD)
- skills/             <- fortiming/skills/ (los mismos procedimientos que en Claude)
- assets/icon.png     <- fortiming/.claude-plugin/icon.png
- assets/logo.png     <- el mismo icono

El servidor MCP tiene que ir dentro del zip desde la primera subida: OpenAI no deja
añadir un MCP a un plugin creado solo con skills. Se usa openai/mcp.json (formato
portable, con «type» y la autenticación) y no fortiming/.mcp.json, que es el de Claude.

Uso, desde la raíz del repositorio:
    python openai/empaquetar.py
Deja fortiming-openai-<versión>.zip en la raíz (excluido de git por *.zip).
"""
import json
import zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
MANIFIESTO = RAIZ / "openai" / "plugin.json"
MCP = RAIZ / "openai" / "mcp.json"
SKILLS = RAIZ / "fortiming" / "skills"
ICONO = RAIZ / "fortiming" / ".claude-plugin" / "icon.png"

LIMITES = {"displayName": 30, "shortDescription": 30, "longDescription": 4000}


def comprobar(manifiesto: dict) -> None:
    interfaz = manifiesto["extensions"]["com.openai"]["interface"]
    for campo, maximo in LIMITES.items():
        largo = len(interfaz[campo])
        assert largo <= maximo, f"{campo}: {largo} caracteres (máximo {maximo})"
    prompts = interfaz["defaultPrompt"]
    assert len(prompts) <= 3, "defaultPrompt: máximo 3"
    assert len(set(prompts)) == len(prompts), "defaultPrompt: repetidos"
    for p in prompts:
        assert len(p) <= 128, f"defaultPrompt de {len(p)} caracteres: {p}"
        assert "@" not in p, f"defaultPrompt con mención: {p}"
    for campo in ("websiteURL", "supportURL", "privacyPolicyURL", "termsOfServiceURL"):
        url = interfaz[campo]
        assert url.startswith("https://") and len(url) <= 1024, f"{campo}: {url}"
    assert manifiesto.get("description"), "falta description"
    assert manifiesto.get("$schema", "").endswith("/plugin.schema.json"), "falta $schema del manifiesto portable"
    casos = manifiesto["extensions"]["com.openai"].get("review", {}).get("test_cases", {})
    assert len(casos.get("positive", [])) >= 5, "hacen falta 5 casos positivos"
    assert len(casos.get("negative", [])) >= 3, "hacen falta 3 casos negativos"
    for caso in casos["positive"]:
        for campo in ("description", "prompt", "tools_triggered", "expected_behavior"):
            assert caso.get(campo), f"caso positivo sin {campo}: {caso.get('prompt')}"
    for caso in casos["negative"]:
        assert caso.get("description") and caso.get("prompt"), f"caso negativo incompleto: {caso}"


def comprobar_mcp(mcp: dict) -> None:
    assert mcp.get("$schema", "").endswith("/mcp.schema.json"), "falta $schema de mcp.json"
    servidores = mcp.get("mcpServers", {})
    assert len(servidores) == 1, "OpenAI admite un solo servidor MCP por plugin"
    servidor = next(iter(servidores.values()))
    assert servidor.get("type") == "streamable-http", "el servidor tiene que ser streamable-http"
    assert servidor.get("url", "").startswith("https://"), "la URL del MCP tiene que ser https"
    auth = servidor["extensions"]["com.openai"]["auth"]
    assert auth.get("type") == "oauth", "el MCP de ForTiming usa OAuth"
    assert "clientId" not in auth.get("client", {}), "sin clientId: el cliente es CIMD"


def main() -> None:
    manifiesto = json.loads(MANIFIESTO.read_text(encoding="utf-8"))
    comprobar(manifiesto)
    comprobar_mcp(json.loads(MCP.read_text(encoding="utf-8")))
    skills = sorted(p for p in SKILLS.rglob("*") if p.is_file())
    assert any(p.name == "SKILL.md" for p in skills), "no hay skills"

    destino = RAIZ / f"fortiming-openai-{manifiesto['version']}.zip"
    with zipfile.ZipFile(destino, "w", zipfile.ZIP_DEFLATED) as z:
        z.write(MANIFIESTO, "plugin.json")
        z.write(MCP, "mcp.json")
        for p in skills:
            z.write(p, (Path("skills") / p.relative_to(SKILLS)).as_posix())
        z.write(ICONO, "assets/icon.png")
        z.write(ICONO, "assets/logo.png")

    with zipfile.ZipFile(destino) as z:
        for nombre in z.namelist():
            print(nombre)
    print(f"\n{destino.name}: {destino.stat().st_size} bytes")


if __name__ == "__main__":
    main()
