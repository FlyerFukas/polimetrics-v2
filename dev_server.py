"""Polimetrics v2 yerel önizleme ve doğrulama sunucusu (Vercel yönlendirmelerini birebir simüle eder)."""

from __future__ import annotations

import json
import pathlib
from typing import Any

from fastapi import FastAPI, Request, Response
from fastapi.responses import FileResponse, JSONResponse

ROOT = pathlib.Path(__file__).resolve().parent
VERI = ROOT / "veri"

MCP_CORS = {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Methods": "POST, GET, OPTIONS",
    "Access-Control-Allow-Headers": "content-type, accept, mcp-protocol-version, mcp-session-id",
}
DATA_CORS = {"Access-Control-Allow-Origin": "*"}

TOOLS = [
    {"name": "veri_dizini", "description": "Polimetrics açık veri dizinini ve eşleştirme kuralını döndürür.", "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False}},
    {"name": "haftalik_radar", "description": "Haftalık Türkiye ve AB regülasyon sinyallerini döndürür.", "inputSchema": {"type": "object", "properties": {"hafta": {"type": "string"}, "bolge": {"type": "string"}, "kaynak_turu": {"type": "string"}, "dikey": {"type": "string"}}, "additionalProperties": False}},
    {"name": "yukumluluk_sablonlari", "description": "143 onaylı yükümlülük şablonunu ve sözlükleri döndürür.", "inputSchema": {"type": "object", "properties": {"dil": {"type": "string"}, "kurum": {"type": "string"}, "alan": {"type": "string"}}, "additionalProperties": False}},
    {"name": "ornek_profiller", "description": "9 örnek şirket profilini döndürür.", "inputSchema": {"type": "object", "properties": {"dil": {"type": "string"}, "kod": {"type": "string"}}, "additionalProperties": False}},
    {"name": "eslestirme_kurali", "description": "İstemci tarafı deterministik eşleştirme kuralını döndürür.", "inputSchema": {"type": "object", "properties": {"dil": {"type": "string"}}, "additionalProperties": False}},
]

app = FastAPI(title="Polimetrics v2 Preview")


@app.options("/mcp")
def mcp_opt() -> Response:
    return Response(status_code=204, headers=MCP_CORS)


@app.get("/mcp")
def mcp_get() -> Response:
    return Response(content=b"", status_code=405, headers={**MCP_CORS, "Allow": "POST, OPTIONS"})


@app.post("/mcp")
async def mcp_post(request: Request) -> Response:
    try:
        msg: dict[str, Any] = await request.json()
    except Exception:
        return JSONResponse({"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}}, headers=MCP_CORS)
    if "id" not in msg:
        return Response(status_code=202, headers=MCP_CORS)
    method = msg.get("method")
    req_id = msg.get("id")
    params = msg.get("params") or {}
    if method == "initialize":
        return JSONResponse({"jsonrpc": "2.0", "id": req_id, "result": {"protocolVersion": "2025-03-26", "capabilities": {"tools": {"listChanged": False}}, "serverInfo": {"name": "polimetrics-mcp", "version": "2.0.0"}}}, headers=MCP_CORS)
    if method == "tools/list":
        return JSONResponse({"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}, headers=MCP_CORS)
    if method == "tools/call":
        tname = params.get("name")
        args = params.get("arguments") or {}
        if tname == "veri_dizini":
            data = json.loads((VERI / "index.json").read_text(encoding="utf-8"))
        elif tname == "haftalik_radar":
            hafta = args.get("hafta") or json.loads((VERI / "index.json").read_text(encoding="utf-8"))["veri_setleri"][0]["son_hafta"]
            data = json.loads((VERI / "hafta" / f"{hafta}.json").read_text(encoding="utf-8"))
        elif tname in {"yukumluluk_sablonlari", "ornek_profiller", "eslestirme_kurali"}:
            fn = "profil.en.json" if args.get("dil") == "en" else "profil.json"
            data = json.loads((VERI / fn).read_text(encoding="utf-8"))
        else:
            return JSONResponse({"jsonrpc": "2.0", "id": req_id, "error": {"code": -32602, "message": "Unknown tool"}}, headers=MCP_CORS)
        return JSONResponse({"jsonrpc": "2.0", "id": req_id, "result": {"content": [{"type": "text", "text": json.dumps(data, ensure_ascii=False)}], "isError": False}}, headers=MCP_CORS)
    return JSONResponse({"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": "Method not found"}}, headers=MCP_CORS)


@app.get("/llms.txt")
def llms() -> FileResponse:
    return FileResponse(ROOT / "llms.txt", media_type="text/plain; charset=utf-8", headers=DATA_CORS)


@app.get("/assets/{filename:path}")
def assets(filename: str) -> Response:
    p = (ROOT / "assets" / filename).resolve()
    if not p.is_relative_to((ROOT / "assets").resolve()) or not p.is_file():
        return Response(status_code=404)
    media = {".css": "text/css; charset=utf-8", ".woff2": "font/woff2"}.get(p.suffix, "application/javascript; charset=utf-8")
    return FileResponse(p, media_type=media)


@app.get("/veri/{subpath:path}")
def veri(subpath: str) -> Response:
    p = (VERI / subpath).resolve()
    if not p.is_relative_to(VERI.resolve()) or not p.is_file():
        return Response(status_code=404, headers=DATA_CORS)
    return FileResponse(p, media_type="application/json; charset=utf-8", headers=DATA_CORS)


@app.get("/")
def home_tr() -> FileResponse:
    return FileResponse(ROOT / "index.html", media_type="text/html; charset=utf-8")


@app.get("/harita/")
@app.get("/harita")
def map_tr() -> FileResponse:
    return FileResponse(ROOT / "harita" / "index.html", media_type="text/html; charset=utf-8")


@app.get("/yontem/")
@app.get("/yontem")
def method_tr() -> FileResponse:
    return FileResponse(ROOT / "yontem" / "index.html", media_type="text/html; charset=utf-8")


@app.get("/karar-ara/")
@app.get("/karar-ara")
def karar_ara() -> FileResponse:
    return FileResponse(ROOT / "karar-ara" / "index.html", media_type="text/html; charset=utf-8")


@app.get("/kurala-sor/")
def kurala_sor() -> FileResponse:
    return FileResponse(ROOT / "kurala-sor" / "index.html", media_type="text/html; charset=utf-8")


@app.get("/en/")
@app.get("/en")
def home_en() -> FileResponse:
    return FileResponse(ROOT / "en" / "index.html", media_type="text/html; charset=utf-8")


@app.get("/en/map/")
@app.get("/en/map")
def map_en() -> FileResponse:
    return FileResponse(ROOT / "en" / "map" / "index.html", media_type="text/html; charset=utf-8")


@app.get("/en/method/")
@app.get("/en/method")
def method_en() -> FileResponse:
    return FileResponse(ROOT / "en" / "method" / "index.html", media_type="text/html; charset=utf-8")


# Kaynaklı cevap (RAG) yalnız yerelde çalışır; paketleri kurulu değilse site önizlemesi onsuz açılır.
try:
    from rag.sunucu import yol as rag_yolu
except ImportError:
    pass
else:
    app.include_router(rag_yolu)
