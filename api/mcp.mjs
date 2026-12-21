import { readFile } from 'node:fs/promises';
import path from 'node:path';

const VERI_DIR = path.join(process.cwd(), 'veri');
const SUPPORTED_VERSIONS = new Set(['2024-11-05', '2025-03-26', '2025-06-18']);
const DEFAULT_VERSION = '2025-03-26';

const MCP_CORS_HEADERS = {
  'Access-Control-Allow-Origin': '*',
  'Access-Control-Allow-Methods': 'POST, GET, OPTIONS',
  'Access-Control-Allow-Headers': 'content-type, accept, mcp-protocol-version, mcp-session-id',
};

const MCP_TOOLS = [
  {
    name: 'veri_dizini',
    description:
      'Polimetrics açık veri dizinini, veri setlerini, son hafta kodunu, eşleştirme kuralını ve kullanım kurallarını döndürür (/veri/index.json).',
    inputSchema: { type: 'object', properties: {}, additionalProperties: false },
    annotations: { readOnlyHint: true, destructiveHint: false, idempotentHint: true },
  },
  {
    name: 'haftalik_radar',
    description:
      'Türkiye ve AB regülasyon sinyallerini döndürür. İsteğe bağlı hafta (ör. 2026-W51), bolge (TR/AB), kaynak_turu (resmi/basin) ve dikey (A/B) ile filtrelenebilir.',
    inputSchema: {
      type: 'object',
      properties: {
        hafta: { type: 'string', description: 'ISO hafta kodu (ör. 2026-W51).' },
        bolge: { type: 'string', enum: ['TR', 'AB'] },
        kaynak_turu: { type: 'string', enum: ['resmi', 'basin'] },
        dikey: { type: 'string', enum: ['A', 'B'] },
      },
      additionalProperties: false,
    },
    annotations: { readOnlyHint: true, destructiveHint: false, idempotentHint: true },
  },
  {
    name: 'yukumluluk_sablonlari',
    description:
      'Onaylı yükümlülük şablonlarını ve sözlükleri döndürür. Şirket verilerinizi sunucuya göndermeyin; eşleştirmeyi istemcide yapın.',
    inputSchema: {
      type: 'object',
      properties: {
        dil: { type: 'string', enum: ['tr', 'en'] },
        kurum: { type: 'string', description: 'Kurum kısa kodu (ör. KVKK, BDDK, BTK, GTB, RK).' },
        alan: { type: 'string', description: 'Uyum alanı (ör. kvkk, dijital, cevre, isg).' },
      },
      additionalProperties: false,
    },
    annotations: { readOnlyHint: true, destructiveHint: false, idempotentHint: true },
  },
  {
    name: 'ornek_profiller',
    description: '9 örnek şirket profilini ve alan sözlüğünü döndürür.',
    inputSchema: {
      type: 'object',
      properties: {
        dil: { type: 'string', enum: ['tr', 'en'] },
        kod: { type: 'string', description: 'Örnek profil kodu (ör. yazilim, eticaret, telekom).' },
      },
      additionalProperties: false,
    },
    annotations: { readOnlyHint: true, destructiveHint: false, idempotentHint: true },
  },
  {
    name: 'eslestirme_kurali',
    description:
      'İstemci tarafında şirket profiliyle yükümlülük şablonlarını eşleştirmek için kullanılan deterministik kuralı ve sözlükleri döndürür.',
    inputSchema: {
      type: 'object',
      properties: {
        dil: { type: 'string', enum: ['tr', 'en'] },
      },
      additionalProperties: false,
    },
    annotations: { readOnlyHint: true, destructiveHint: false, idempotentHint: true },
  },
];

async function readJson(relPath) {
  const raw = await readFile(path.join(VERI_DIR, relPath), 'utf8');
  return JSON.parse(raw);
}

async function executeTool(name, args = {}) {
  if (name === 'veri_dizini') {
    const data = await readJson('index.json');
    return { content: [{ type: 'text', text: JSON.stringify(data, null, 2) }], isError: false };
  }

  if (name === 'haftalik_radar') {
    const indexData = await readJson('index.json');
    const latest = indexData.veri_setleri?.find((d) => d.son_hafta)?.son_hafta || '2026-W51';
    const hafta = String(args.hafta || latest);
    if (!/^[0-9]{4}-W[0-9]{2}$/.test(hafta)) {
      return { content: [{ type: 'text', text: 'Geçersiz hafta formatı (YYYY-WXX bekleniyor).' }], isError: true };
    }
    const radar = await readJson(path.join('hafta', `${hafta}.json`));
    let kayitlar = radar.kayitlar || [];
    if (args.bolge) kayitlar = kayitlar.filter((r) => r.bolge === args.bolge);
    if (args.kaynak_turu) kayitlar = kayitlar.filter((r) => r.kaynak_turu === args.kaynak_turu);
    if (args.dikey) kayitlar = kayitlar.filter((r) => r.dikey === args.dikey);
    const out = { ...radar, kayit_sayisi: kayitlar.length, kayitlar };
    return { content: [{ type: 'text', text: JSON.stringify(out, null, 2) }], isError: false };
  }

  if (name === 'yukumluluk_sablonlari') {
    const file = args.dil === 'en' ? 'profil.en.json' : 'profil.json';
    const cat = await readJson(file);
    let sablonlar = cat.sablonlar || [];
    if (args.kurum) sablonlar = sablonlar.filter((s) => s.kurum === args.kurum);
    if (args.alan) sablonlar = sablonlar.filter((s) => s.alan === args.alan);
    const out = {
      surum: cat.surum,
      onay: cat.onay,
      uyari: cat.uyari,
      sozluk: cat.sozluk,
      sablon_sayisi: sablonlar.length,
      sablonlar,
    };
    return { content: [{ type: 'text', text: JSON.stringify(out, null, 2) }], isError: false };
  }

  if (name === 'ornek_profiller') {
    const file = args.dil === 'en' ? 'profil.en.json' : 'profil.json';
    const cat = await readJson(file);
    let profiller = cat.profiller || [];
    if (args.kod) profiller = profiller.filter((p) => p.kod === args.kod);
    const out = { uyari: cat.uyari, sozluk: cat.sozluk, profiller };
    return { content: [{ type: 'text', text: JSON.stringify(out, null, 2) }], isError: false };
  }

  if (name === 'eslestirme_kurali') {
    const file = args.dil === 'en' ? 'profil.en.json' : 'profil.json';
    const [indexData, cat] = await Promise.all([readJson('index.json'), readJson(file)]);
    const out = {
      eslestirme_kurali: indexData.eslestirme_kurali,
      kullanim_kurallari: indexData.kullanim_kurallari,
      sozluk: cat.sozluk,
    };
    return { content: [{ type: 'text', text: JSON.stringify(out, null, 2) }], isError: false };
  }

  return null;
}

async function handleRpcItem(msg) {
  if (!msg || typeof msg !== 'object' || msg.jsonrpc !== '2.0') {
    return { jsonrpc: '2.0', id: msg?.id ?? null, error: { code: -32600, message: 'Invalid Request' } };
  }
  if (!('id' in msg)) {
    return null;
  }
  const { id, method, params = {} } = msg;
  if (typeof method !== 'string') {
    return { jsonrpc: '2.0', id, error: { code: -32600, message: 'Invalid Request: missing method' } };
  }

  if (method === 'initialize') {
    const reqVer = String(params?.protocolVersion || DEFAULT_VERSION);
    const protocolVersion = SUPPORTED_VERSIONS.has(reqVer) ? reqVer : DEFAULT_VERSION;
    return {
      jsonrpc: '2.0',
      id,
      result: {
        protocolVersion,
        capabilities: { tools: { listChanged: false } },
        serverInfo: { name: 'polimetrics-mcp', version: '2.0.0' },
        instructions:
          'Polimetrics salt okunur MCP sunucusu. Şirket verilerinizi sunucuya göndermeyin; şablonları ve kuralı çekip eşleştirmeyi istemcide yapın.',
      },
    };
  }

  if (method === 'ping') {
    return { jsonrpc: '2.0', id, result: {} };
  }

  if (method === 'tools/list') {
    return { jsonrpc: '2.0', id, result: { tools: MCP_TOOLS } };
  }

  if (method === 'tools/call') {
    if (!params || typeof params.name !== 'string') {
      return { jsonrpc: '2.0', id, error: { code: -32602, message: "Invalid params: 'name' required" } };
    }
    try {
      const toolResult = await executeTool(params.name, params.arguments || {});
      if (!toolResult) {
        return { jsonrpc: '2.0', id, error: { code: -32602, message: `Unknown tool: ${params.name}` } };
      }
      return { jsonrpc: '2.0', id, result: toolResult };
    } catch (err) {
      console.error('MCP tool execution error:', err?.message || 'unknown');
      return {
        jsonrpc: '2.0',
        id,
        result: { content: [{ type: 'text', text: 'İstenen veri kaynağı okunamadı.' }], isError: true },
      };
    }
  }

  return { jsonrpc: '2.0', id, error: { code: -32601, message: `Method not found: ${method}` } };
}

export async function OPTIONS() {
  return new Response(null, { status: 204, headers: MCP_CORS_HEADERS });
}

export async function GET() {
  return new Response(null, {
    status: 405,
    headers: { ...MCP_CORS_HEADERS, Allow: 'POST, OPTIONS' },
  });
}

export async function POST(request) {
  let payload;
  try {
    payload = await request.json();
  } catch {
    return Response.json(
      { jsonrpc: '2.0', id: null, error: { code: -32700, message: 'Parse error' } },
      { status: 200, headers: MCP_CORS_HEADERS }
    );
  }

  if (Array.isArray(payload)) {
    if (payload.length === 0) {
      return Response.json(
        { jsonrpc: '2.0', id: null, error: { code: -32600, message: 'Invalid Request' } },
        { status: 200, headers: MCP_CORS_HEADERS }
      );
    }
    const results = (await Promise.all(payload.map((item) => handleRpcItem(item)))).filter(Boolean);
    if (results.length === 0) {
      return new Response(null, { status: 202, headers: MCP_CORS_HEADERS });
    }
    return Response.json(results, { status: 200, headers: MCP_CORS_HEADERS });
  }

  const single = await handleRpcItem(payload);
  if (!single) {
    return new Response(null, { status: 202, headers: MCP_CORS_HEADERS });
  }
  return Response.json(single, { status: 200, headers: MCP_CORS_HEADERS });
}
