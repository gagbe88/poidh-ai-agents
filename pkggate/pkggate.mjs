#!/usr/bin/env node
// PkgGate: pre-install package firewall. Text in on stdin, verdict out.
// Checks npm, PyPI, crates.io and Go modules against live registries + OSV.
// No dependencies. Never installs anything. Buyer text is untrusted: it is
// only parsed, never executed, and package names are validated before use.
import { readFileSync } from 'node:fs';

const MAX_PKGS = 35;
const MAX_BYTES = 64 * 1024;
const TIMEOUT_MS = 3500;
const UA = 'PkgGate/1.0 (pre-install checker; contact via github gagbe88)';

const NODE_BUILTINS = new Set(['fs','path','crypto','http','https','os','util','events','stream','child_process','net','tls','url','zlib','buffer','process','assert','dns','readline','worker_threads','perf_hooks','async_hooks','cluster','dgram','domain','inspector','module','punycode','querystring','string_decoder','timers','tty','v8','vm','wasi','sea','test','trace_events','diagnostics_channel','repl','constants','sys']);
const PY_BUILTINS = new Set(['os','sys','json','re','math','random','time','datetime','collections','itertools','functools','pathlib','typing','urllib','http','io','string','hashlib','hmac','secrets','socket','threading','subprocess','shutil','glob','csv','sqlite3','logging','unittest','argparse','dataclasses','enum','abc','copy','pickle','struct','base64','uuid','decimal','fractions','statistics','operator','contextlib','warnings','traceback','inspect','ast','dis','gc','weakref','array','queue','heapq','bisect','calendar','locale','gettext','codecs','unicodedata','difflib','textwrap','pprint','reprlib','numbers','cmath','array','mmap','ctypes','multiprocessing','concurrent','asyncio','email','html','xml','webbrowser','tarfile','zipfile','gzip','bz2','lzma','configparser','netrc','plistlib','tempfile','fileinput','stat','filecmp','linecache','tokenize','keyword','token','symbol','code','codeop','pdb','profile','timeit','trace','tracemalloc','idlelib','tkinter','turtle','ensurepip','venv','zipapp','importlib','pkgutil','modulefinder','runpy','site','distutils','setuptools']);
const POPULAR = {
  npm: ['react','react-dom','next','vue','angular','express','lodash','axios','typescript','vite','webpack','ethers','viem','wagmi','hardhat','@solana/web3.js','@openzeppelin/contracts','zod','prisma','tailwindcss','eslint','prettier','jest','mocha','chalk','commander','dotenv','cors','mongoose','jsonwebtoken','bcrypt','uuid','dayjs','moment','socket.io','redis','pg','mysql2','sequelize','passport','nodemon','ts-node','tsx','esbuild','rollup','parcel','babel','@babel/core','@types/node','@types/react','react-router-dom','redux','@reduxjs/toolkit','zustand','framer-motion','three','@react-three/fiber','graphql','apollo-server','@apollo/client','urql','swr','@tanstack/react-query','react-hook-form','yup','joi','class-validator','reflect-metadata','rxjs','@nestjs/core','fastify','koa','hapi','socket.io-client','ws','node-fetch','undici','got','superagent','cheerio','puppeteer','playwright','cypress','vitest','@testing-library/react','storybook','@storybook/react','turbo','nx','lerna','changeset','semantic-release','husky','lint-staged','commitlint','standard-version'],
  pypi: ['requests','numpy','pandas','django','flask','fastapi','sqlalchemy','pytest','pip','setuptools','wheel','pillow','scipy','scikit-learn','tensorflow','torch','transformers','openai','anthropic','langchain','pydantic','uvicorn','gunicorn','celery','redis','psycopg2','psycopg2-binary','mysqlclient','boto3','google-cloud-storage','azure-storage-blob','cryptography','pyjwt','passlib','bcrypt','python-dotenv','click','typer','rich','tqdm','matplotlib','seaborn','plotly','streamlit','gradio','huggingface-hub','datasets','accelerate','peft','trl','bitsandbytes','einops','timm','opencv-python','beautifulsoup4','lxml','selenium','playwright','httpx','aiohttp','websockets','starlette','jinja2','markupsafe','werkzeug','itsdangerous','blinker','email-validator','python-multipart','aiofiles','orjson','ujson','msgpack','protobuf','grpcio','kafka-python','pymongo','motor','elasticsearch','pinecone-client','chromadb','qdrant-client','weaviate-client','faiss-cpu','sentence-transformers'],
  cargo: ['serde','serde_json','tokio','axum','actix-web','rocket','warp','reqwest','clap','anyhow','thiserror','rand','regex','log','env_logger','tracing','tracing-subscriber','uuid','chrono','time','url','http','hyper','tower','futures','async-trait','pin-project','bytes','once_cell','lazy_static','itertools','num-traits','libc','winapi','syn','quote','proc-macro2','cargo','rustc-serialize','semver','toml','config','dotenvy','sqlx','diesel','sea-orm','redis','mongodb','postgres','mysql','rusqlite','sled','rocksdb','bincode','postcard','rmp-serde','ciborium','flate2','zip','tar','walkdir','glob','notify','image','egui','bevy','wgpu','winit','glam','nalgebra','ndarray','polars','arrow','datafusion'],
  go: ['github.com/gin-gonic/gin','github.com/labstack/echo','github.com/gofiber/fiber','github.com/go-chi/chi','github.com/gorilla/mux','github.com/spf13/cobra','github.com/spf13/viper','github.com/stretchr/testify','github.com/sirupsen/logrus','go.uber.org/zap','github.com/pkg/errors','github.com/google/uuid','github.com/lib/pq','github.com/jackc/pgx','gorm.io/gorm','github.com/go-redis/redis','github.com/redis/go-redis','github.com/segmentio/kafka-go','github.com/nats-io/nats.go','google.golang.org/grpc','github.com/golang/protobuf','github.com/dgrijalva/jwt-go','github.com/golang-jwt/jwt','github.com/ethereum/go-ethereum','github.com/btcsuite/btcd','github.com/cosmos/cosmos-sdk','github.com/prometheus/client_golang','github.com/aws/aws-sdk-go','github.com/aws/aws-sdk-go-v2','cloud.google.com/go','github.com/Azure/azure-sdk-for-go','k8s.io/client-go','sigs.k8s.io/controller-runtime','github.com/hashicorp/terraform','github.com/docker/docker','github.com/containerd/containerd'],
};

function editDistance(a, b) {
  if (Math.abs(a.length - b.length) > 2) return 99;
  const dp = Array.from({length: a.length + 1}, (_, i) => [i, ...Array(b.length).fill(0)]);
  for (let j = 0; j <= b.length; j++) dp[0][j] = j;
  for (let i = 1; i <= a.length; i++) for (let j = 1; j <= b.length; j++) {
    dp[i][j] = Math.min(dp[i-1][j] + 1, dp[i][j-1] + 1, dp[i-1][j-1] + (a[i-1] === b[j-1] ? 0 : 1));
  }
  return dp[a.length][b.length];
}
function typosquatOf(eco, name) {
  const base = name.toLowerCase().replace(/^@[^/]+\//, '');
  for (const p of POPULAR[eco] || []) {
    const pb = p.toLowerCase().replace(/^@[^/]+\//, '');
    if (base === pb) return null;
    if (base.length >= 4 && editDistance(base, pb) === 1) return p;
    // transposition
    for (let i = 0; i < base.length - 1; i++) {
      if (base.slice(0,i) + base[i+1] + base[i] + base.slice(i+2) === pb) return p;
    }
  }
  return null;
}

const NAME_RE = {
  npm: /^(@[a-z0-9][a-z0-9._-]*\/)?[a-z0-9][a-z0-9._-]*$/i,
  pypi: /^[a-z0-9][a-z0-9._-]*$/i,
  cargo: /^[a-z0-9][a-z0-9_-]*$/i,
  go: /^[a-z0-9][a-z0-9._~/-]*\.[a-z]{2,}(\/[a-z0-9._~/-]*)?$/i,
};

export function parseInput(raw) {
  let text = String(raw || '').slice(0, MAX_BYTES);
  let format = 'text';
  const lines = text.split(/\r?\n/);
  if (/^\s*#\s*format=json/i.test(lines[0] || '')) { format = 'json'; lines.shift(); text = lines.join('\n'); }
  const pkgs = []; const seen = new Set();
  const add = (eco, name, version) => {
    name = String(name || '').trim().replace(/[,;]+$/, '');
    version = version ? String(version).trim().replace(/^[\^~=<>!v]+/, '').replace(/[,;]+$/, '') : null;
    if (!name || name.startsWith('-') || name.startsWith('.') || name.includes('://') || name.includes('git+')) {
      if (name) pkgs.push({eco, name, version, skip: 'not a registry package (path, url or flag), check it by hand'});
      return;
    }
    const key = eco + ':' + name.toLowerCase();
    if (seen.has(key)) return; seen.add(key);
    pkgs.push({eco, name, version});
  };
  const trimmed = text.trim();
  // JSON manifest (package.json)
  if (trimmed.startsWith('{')) {
    try {
      const j = JSON.parse(trimmed);
      let found = false;
      for (const field of ['dependencies','devDependencies','peerDependencies','optionalDependencies']) {
        if (j[field] && typeof j[field] === 'object') {
          found = true;
          for (const [n, v] of Object.entries(j[field])) {
            if (/^(workspace:|file:|link:|git\+|https?:)/.test(String(v))) pkgs.push({eco:'npm', name:n, version:String(v), skip:'local or git dependency, not on the registry, audit the source yourself'});
            else add('npm', n, String(v).replace(/^[^\d]*/, ''));
          }
        }
      }
      if (found) return finish(pkgs, format);
      if (j.input) return parseInput(j.input);
    } catch { /* fall through */ }
  }
  // go.mod
  if (/^\s*module\s+\S+/m.test(text) && /^\s*require\s/m.test(text)) {
    for (const m of text.matchAll(/^\s*(?:require\s+)?([a-z0-9][\w.~/-]*\.[a-z]{2,}[\w.~/-]*)\s+v?([\d][\w.+-]*)/gim)) add('go', m[1], m[2]);
    if (pkgs.length) return finish(pkgs, format);
  }
  // Cargo.toml / pyproject rough sections
  const cargoSection = text.match(/\[dependencies\]([\s\S]*?)(\n\[|$)/);
  if (cargoSection) {
    for (const m of cargoSection[1].matchAll(/^\s*([a-z0-9_-]+)\s*=\s*(?:"([^"]+)"|\{[^}]*version\s*=\s*"([^"]+)")/gim)) add('cargo', m[1], m[2] || m[3]);
    if (pkgs.length) return finish(pkgs, format);
  }
  const pyDeps = text.match(/dependencies\s*=\s*\[([\s\S]*?)\]/);
  if (pyDeps && /\[project\]|\[tool\.poetry/.test(text)) {
    for (const m of pyDeps[1].matchAll(/"([a-z0-9._-]+)(?:\[[^\]]*\])?\s*(?:[><=~!]=?\s*([\d][\w.]*))?[^"]*"/gi)) add('pypi', m[1], m[2]);
    if (pkgs.length) return finish(pkgs, format);
  }
  // Line by line: commands, shorthand, requirements
  for (let line of lines) {
    line = line.replace(/^\s*[$>]\s*/, '').replace(/```[a-z]*/g, '').trim();
    if (!line || line.startsWith('#')) continue;
    let m;
    if ((m = line.match(/^(npm|pnpm|yarn|bun)\s+(?:i|install|add)\s+(.+)$/i))) {
      for (const tok of m[2].split(/\s+/)) { const p = splitVersion(tok, 'npm'); if (p) add('npm', p[0], p[1]); }
      continue;
    }
    if ((m = line.match(/^(?:pip3?|uv|poetry|pipx)\s+(?:install|add)\s+(.+)$/i))) {
      for (const tok of m[1].split(/\s+/)) { const p = splitVersion(tok, 'pypi'); if (p) add('pypi', p[0], p[1]); }
      continue;
    }
    if ((m = line.match(/^cargo\s+add\s+(.+)$/i))) {
      for (const tok of m[1].split(/\s+/)) { const p = splitVersion(tok, 'cargo'); if (p) add('cargo', p[0], p[1]); }
      continue;
    }
    if ((m = line.match(/^go\s+(?:get|install)\s+(.+)$/i))) {
      for (const tok of m[1].split(/\s+/)) { const p = splitVersion(tok, 'go'); if (p) add('go', p[0], p[1]); }
      continue;
    }
    if ((m = line.match(/^(npm|pypi|cargo|go):\s*(\S+)$/i))) {
      const eco = m[1].toLowerCase(); const p = splitVersion(m[2], eco); if (p) add(eco, p[0], p[1]);
      continue;
    }
    // requirements.txt style
    if ((m = line.match(/^([a-z0-9][a-z0-9._-]*)(?:\[[^\]]*\])?\s*(?:==|>=|<=|~=|!=|>|<)\s*([\d][\w.]*)/i))) { add('pypi', m[1], m[2]); continue; }
    // bare shorthand list, comma or space separated, only if every token looks like a package
    const toks = line.split(/[\s,]+/).filter(Boolean);
    if (toks.length && toks.every(t => /^(@[\w.-]+\/)?[\w][\w.-]*(@[\w.+-]+)?$/.test(t))) {
      for (const tok of toks) { const p = splitVersion(tok, 'npm'); if (p) add('npm', p[0], p[1]); }
    }
  }
  return finish(pkgs, format);
}
function splitVersion(tok, eco) {
  tok = tok.replace(/^["']|["']$/g, '');
  if (!tok || tok.startsWith('-')) return null;
  if (eco === 'pypi') {
    const m = tok.match(/^([a-z0-9][a-z0-9._-]*)(?:\[[^\]]*\])?(?:==|>=|<=|~=|!=|>|<|@)?([\d][\w.]*)?$/i);
    return m ? [m[1], m[2] || null] : null;
  }
  if (eco === 'go') {
    const at = tok.lastIndexOf('@');
    return at > 0 ? [tok.slice(0, at), tok.slice(at + 1)] : [tok, null];
  }
  const at = tok.lastIndexOf('@');
  if (at > 0) return [tok.slice(0, at), tok.slice(at + 1)];
  return [tok, null];
}
function finish(pkgs, format) {
  const truncated = pkgs.length > MAX_PKGS;
  return { pkgs: pkgs.slice(0, MAX_PKGS), truncated, total: pkgs.length, format };
}

async function fetchJson(url, opts = {}) {
  const ctl = new AbortController();
  const t = setTimeout(() => ctl.abort(), TIMEOUT_MS);
  try {
    const r = await fetch(url, {...opts, signal: ctl.signal, headers: {'user-agent': UA, accept: 'application/json', ...(opts.headers || {})}});
    if (r.status === 404) return {status: 404};
    if (!r.ok) return {status: r.status};
    return {status: 200, json: await r.json()};
  } catch { return {status: 0}; } finally { clearTimeout(t); }
}

async function checkOne(p) {
  const out = {eco: p.eco, name: p.name, version: p.version || null, status: 'PASS', reasons: [], latest: null, fix: null};
  if (p.skip) { out.status = 'SKIP'; out.reasons.push(p.skip); return out; }
  if (!NAME_RE[p.eco].test(p.name)) { out.status = 'BLOCK'; out.reasons.push('name is not a valid ' + p.eco + ' package name, do not install'); return out; }
  const lower = p.name.toLowerCase();
  if (p.eco === 'npm' && NODE_BUILTINS.has(lower)) { out.status = 'WARN'; out.reasons.push('shadows the Node built-in "' + lower + '", a classic supply chain trick, you almost certainly do not need this package'); }
  if (p.eco === 'pypi' && PY_BUILTINS.has(lower.replace(/-/g, '_'))) { out.status = 'WARN'; out.reasons.push('shadows the Python standard library module "' + lower + '", check you really mean the PyPI package'); }
  const typo = typosquatOf(p.eco, p.name);
  if (typo) { out.reasons.push('one letter away from popular package "' + typo + '", possible typosquat, check the spelling against the official docs'); if (out.status === 'PASS') out.status = 'WARN'; }

  let created = null, deprecated = null, installScript = false, exists = null;
  if (p.eco === 'npm') {
    const r = await fetchJson('https://registry.npmjs.org/' + encodeURIComponent(p.name).replace('%40', '@'));
    if (r.status === 404) exists = false;
    else if (r.status === 200) {
      exists = true;
      const j = r.json;
      out.latest = j['dist-tags']?.latest || null;
      created = j.time?.created || null;
      const ver = (p.version && j.versions?.[p.version]) ? p.version : out.latest;
      const meta = ver ? j.versions?.[ver] : null;
      if (meta?.deprecated) deprecated = String(meta.deprecated).slice(0, 160);
      const scripts = meta?.scripts || {};
      installScript = Boolean(scripts.preinstall || scripts.install || scripts.postinstall);
      if (p.version && j.versions && !j.versions[p.version]) { out.status = 'BLOCK'; out.reasons.push('version ' + p.version + ' does not exist on npm, latest is ' + out.latest + ', an AI may have invented it'); }
    }
  } else if (p.eco === 'pypi') {
    const r = await fetchJson('https://pypi.org/pypi/' + encodeURIComponent(p.name) + '/json');
    if (r.status === 404) exists = false;
    else if (r.status === 200) {
      exists = true;
      out.latest = r.json.info?.version || null;
      const uploads = Object.values(r.json.releases || {}).flat().map(f => f.upload_time_iso_8601).filter(Boolean).sort();
      created = uploads[0] || null;
      if (p.version && r.json.releases && !r.json.releases[p.version]) { out.status = 'BLOCK'; out.reasons.push('version ' + p.version + ' does not exist on PyPI, latest is ' + out.latest); }
    }
  } else if (p.eco === 'cargo') {
    const r = await fetchJson('https://crates.io/api/v1/crates/' + encodeURIComponent(p.name));
    if (r.status === 404) exists = false;
    else if (r.status === 200) {
      exists = true;
      out.latest = r.json.crate?.max_stable_version || r.json.crate?.newest_version || null;
      created = r.json.crate?.created_at || null;
      const v = (r.json.versions || []).find(x => x.num === (p.version || out.latest));
      if (v?.yanked) { out.status = 'BLOCK'; out.reasons.push('this version is yanked on crates.io'); }
    }
  } else if (p.eco === 'go') {
    const mod = p.name.replace(/([A-Z])/g, c => '!' + c.toLowerCase());
    const r = await fetchJson('https://proxy.golang.org/' + mod + '/@latest');
    if (r.status === 404 || r.status === 410) exists = false;
    else if (r.status === 200) { exists = true; out.latest = r.json.Version || null; }
  }

  if (exists === false) {
    out.status = 'BLOCK';
    out.reasons.unshift('does not exist on ' + p.eco + ', hallucinated or removed package, installing it hands the name to whoever registers it first');
    return out;
  }
  if (exists === null) {
    if (out.status === 'PASS') out.status = 'UNVERIFIED';
    out.reasons.push('registry did not answer in time, not verified, retry before installing');
    return out;
  }
  const ageDays = created ? Math.floor((Date.now() - Date.parse(created)) / 86400000) : null;
  if (ageDays !== null && ageDays < 30) {
    out.reasons.push('first published ' + ageDays + ' day(s) ago, very new, treat with suspicion');
    if (out.status === 'PASS') out.status = 'WARN';
  }
  if (deprecated) { out.reasons.push('deprecated: ' + deprecated); if (out.status === 'PASS') out.status = 'WARN'; }
  if (installScript) {
    const young = ageDays !== null && ageDays < 180;
    out.reasons.push('runs an install script on your machine' + (young ? ' and the package is young, that combination is how wallets get drained' : ', normal for big tools, still worth knowing'));
    if (young || typo) out.status = 'BLOCK'; else if (out.status === 'PASS') out.status = 'WARN';
  }
  // OSV vulnerabilities for the requested or latest version
  const osvEco = {npm: 'npm', pypi: 'PyPI', cargo: 'crates.io', go: 'Go'}[p.eco];
  const verForOsv = p.version || (out.latest ? String(out.latest).replace(/^v/, '') : null);
  if (verForOsv) {
    const r = await fetchJson('https://api.osv.dev/v1/query', {method: 'POST', headers: {'content-type': 'application/json'}, body: JSON.stringify({version: verForOsv, package: {name: p.name, ecosystem: osvEco}})});
    const vulns = r.json?.vulns || [];
    if (vulns.length) {
      const ids = vulns.slice(0, 4).map(v => v.id).join(', ');
      out.status = 'BLOCK';
      out.reasons.push(vulns.length + ' known vulnerabilit' + (vulns.length === 1 ? 'y' : 'ies') + ' in ' + verForOsv + ' (' + ids + (vulns.length > 4 ? ', ...' : '') + '), upgrade before installing');
      if (out.latest && String(out.latest).replace(/^v/, '') !== verForOsv) out.fix = 'use ' + p.name + '@' + out.latest + ' or newer, then recheck';
    }
  }
  if (out.status === 'PASS' && !out.reasons.length) out.reasons.push('exists, no known vulnerabilities in ' + (verForOsv || 'latest') + ', no install script, not a lookalike');
  return out;
}

export async function run(raw) {
  const {pkgs, truncated, total, format} = parseInput(raw);
  if (!pkgs.length) {
    const usage = [
      'PkgGate: paste an install command or manifest, get a BLOCK, WARN or PASS per package before anything runs.',
      'Examples:',
      '  npm install ethers@5.7.2 lodash totally-invented-pkg-xyz',
      '  pip install requests==2.19.0 django',
      '  cargo add serde tokio',
      '  go get github.com/gin-gonic/gin',
      '  npm:zod@3.23.8   (one per line, npm, pypi, cargo or go)',
      'Or paste a whole package.json, requirements.txt, Cargo.toml or go.mod.',
      'First line "# format=json" returns JSON for agents.',
    ].join('\n');
    return format === 'json' ? JSON.stringify({error: 'no packages found', usage}) : usage;
  }
  const results = await Promise.all(pkgs.map(checkOne));
  const counts = {BLOCK: 0, WARN: 0, PASS: 0, SKIP: 0, UNVERIFIED: 0};
  for (const r of results) counts[r.status] = (counts[r.status] || 0) + 1;
  const verdict = counts.BLOCK ? 'BLOCK' : (counts.WARN || counts.UNVERIFIED) ? 'WARN' : 'PASS';
  if (format === 'json') return JSON.stringify({verdict, counts, truncated, total, results}, null, 2);
  const ecos = [...new Set(results.map(r => r.eco))].join(', ');
  const out = ['PkgGate verdict: ' + verdict + '  (' + results.length + ' package(s), ' + ecos + ')'];
  if (truncated) out.push('Note: input had ' + total + ' packages, checked the first ' + MAX_PKGS + ', send the rest in a second request.');
  for (const r of results) {
    out.push('[' + r.status + '] ' + r.eco + ':' + r.name + (r.version ? '@' + r.version : '') + (r.latest ? ' (latest ' + r.latest + ')' : ''));
    for (const reason of r.reasons) out.push('  - ' + reason);
    if (r.fix) out.push('  fix: ' + r.fix);
  }
  out.push('Summary: ' + counts.BLOCK + ' block, ' + counts.WARN + ' warn, ' + counts.PASS + ' pass, ' + counts.SKIP + ' skip, ' + counts.UNVERIFIED + ' unverified.');
  out.push(verdict === 'BLOCK' ? 'Do not run that install as written.' : verdict === 'WARN' ? 'Read the warnings before you run it.' : 'Nothing flagged. Still pin versions and keep secrets out of the install folder.');
  return out.join('\n');
}

const isMain = import.meta.url === 'file://' + process.argv[1];
if (isMain) {
  let raw = '';
  if (process.argv[2]) raw = process.argv.slice(2).join(' ');
  else { try { raw = readFileSync(0, 'utf8'); } catch { raw = ''; } }
  console.log(await run(raw));
}
