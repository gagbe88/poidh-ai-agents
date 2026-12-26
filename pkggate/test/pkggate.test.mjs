import { test } from 'node:test';
import assert from 'node:assert';
import { parseInput, run } from '../pkggate.mjs';

test('parses npm command with versions and scope', () => {
  const { pkgs } = parseInput('npm install ethers@5.7.2 @solana/web3.js zod');
  assert.deepEqual(pkgs.map(p => p.name), ['ethers', '@solana/web3.js', 'zod']);
  assert.equal(pkgs[0].version, '5.7.2');
});
test('parses pip, cargo, go, shorthand', () => {
  assert.equal(parseInput('pip install requests==2.19.0 django').pkgs[0].version, '2.19.0');
  assert.equal(parseInput('cargo add serde tokio').pkgs.length, 2);
  assert.equal(parseInput('go get github.com/gin-gonic/gin@v1.9.1').pkgs[0].eco, 'go');
  assert.equal(parseInput('pypi:httpx@0.27.0').pkgs[0].eco, 'pypi');
});
test('parses package.json and skips workspace deps', () => {
  const { pkgs } = parseInput(JSON.stringify({dependencies: {react: '^18.2.0', local: 'workspace:*'}}));
  assert.equal(pkgs[0].name, 'react'); assert.equal(pkgs[0].version, '18.2.0');
  assert.ok(pkgs[1].skip);
});
test('parses requirements and go.mod and Cargo.toml', () => {
  assert.equal(parseInput('requests==2.19.0\nflask>=3.0').pkgs.length, 2);
  assert.ok(parseInput('module example.com/x\nrequire github.com/gin-gonic/gin v1.9.1').pkgs.length >= 1);
  assert.equal(parseInput('[dependencies]\nserde = "1.0"\ntokio = { version = "1" }').pkgs.length, 2);
});
test('caps at 35 with truncation flag', () => {
  const many = 'npm install ' + Array.from({length: 40}, (_, i) => 'pkg' + i).join(' ');
  const r = parseInput(many); assert.equal(r.pkgs.length, 35); assert.equal(r.truncated, true);
});
test('empty input gives usage', async () => { assert.match(await run(''), /PkgGate/); });
test('live: hallucinated package blocks, real passes or warns', async () => {
  const out = await run('npm install zod totally-invented-pkggate-xyz-123');
  assert.match(out, /\[BLOCK\] npm:totally-invented-pkggate-xyz-123/);
  assert.match(out, /verdict: BLOCK/);
});
test('live: known vulnerable old version blocks with advisory', async () => {
  const out = await run('pip install requests==2.19.0');
  assert.match(out, /\[BLOCK\] pypi:requests@2\.19\.0/);
});
test('live: builtin shadow warns, typosquat warns', async () => {
  const out = await run('npm install crypto lodahs');
  assert.match(out, /shadows the Node built-in/);
  assert.match(out, /one letter away from popular package "lodash"/);
});
test('json format', async () => {
  const out = JSON.parse(await run('# format=json\nnpm install zod'));
  assert.ok(['PASS','WARN','BLOCK'].includes(out.verdict));
  assert.equal(out.results[0].name, 'zod');
});
