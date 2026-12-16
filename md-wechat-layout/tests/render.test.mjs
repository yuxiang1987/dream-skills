import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { convert, normalizeObsidian, preview } from '../scripts/render.mjs';

test('两种主题保留正文、内联样式、代码高亮，外链转参考资料', () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'wechat-test-'));
  const input = path.join(dir, '文章.md');
  fs.writeFileSync(input, '---\ntitle: 隐藏属性\n---\n# 测试标题\n\n正文 **强调**\n\n## 小节\n\n[来源](https://example.com)\n\n```js\nconst x = 1;\n```\n\n|甲|乙|\n|--|--|\n|1|2|');
  for (const theme of ['青山绿水', '薄荷气泡']) {
    const result = convert(input, { theme, linkFootnotes: true });
    assert.match(result.html, /测试标题/);
    assert.match(result.html, /style="/);
    assert.match(result.html, /<table/);
    assert.match(result.html, /参考资料/);
    assert.match(result.html, /<\/span> \[1\]/);
    assert.doesNotMatch(result.html, /vertical-align:super/);
    assert.match(result.html, /const/);
    assert.match(result.html, /background-color:#ff5f56/);
    assert.match(result.html, /background-color:#ffffff;padding:14px 16px/);
    assert.doesNotMatch(result.html, /隐藏属性|data-line=/);
    assert.doesNotMatch(result.html, /<span[^>]*background-image:[^>]*gradient/);
    assert.match(result.html, /<p[^>]*line-height:28.5px/);
  }
  assert.notEqual(convert(input, { theme: '雾蓝气泡' }).html, convert(input, { theme: '薄荷气泡' }).html);
  assert.doesNotMatch(convert(input, { theme: '雾蓝气泡' }).html, /参考资料/);
  assert.match(convert(input, { theme: '雾蓝气泡' }).html, /font-size:15px;line-height:28.5px/);
  assert.match(convert(input, { theme: '青山绿水' }).html, /<p[^>]*>正文 <strong[^>]*>强调<\/strong><\/p>/);
  assert.equal(convert(input, { theme: '雾蓝气泡' }).theme, '雾蓝气泡');
  assert.doesNotMatch(convert(input, { theme: '雾蓝气泡' }).html, /background-color:#f0f5fa;border:1px dashed #b8cee2/);
  assert.match(convert(input, { theme: '雾蓝气泡' }).html, /color:#315b83/);
  assert.equal(convert(input, { theme: 'mist-blue' }).html, convert(input, { theme: '雾蓝气泡' }).html);
  assert.match(convert(input, { theme: '雾蓝气泡' }).html, /<strong/);
  const mint = convert(input, { theme: '薄荷气泡' }).html;
  assert.match(mint, /<h2[^>]*font-size:17.25px;line-height:32.77px;[^>]*>✧ 小节<\/h2>/);
  assert.doesNotMatch(mint, /<h2[^>]*><span/);
});

test('整段加粗与同行连续加粗均正确解析为普通粗体，不残留星号', () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'wechat-bold-'));
  const input = path.join(dir, '文章.md');
  fs.writeFileSync(input, '**整段加粗**\n\n下面是方案，**信息建筑派·瑞士网格**、**东方哲学派·无印留白**、**运动诗学派·Whoop 仪表**，以及 **日常办公**、**代码开发**、**设计创意** 三个按钮。\n\n> 真正引用');
  const html = convert(input, { theme: '雾蓝气泡', authorBio: false }).html;
  assert.match(html, /<p[^>]*><strong[^>]*>整段加粗<\/strong><\/p>/);
  assert.doesNotMatch(html, /<p[^>]*background-color:#f0f5fa[^>]*>整段加粗<\/p>/);
  assert.doesNotMatch(html, /\*\*/);
  for (const phrase of ['信息建筑派·瑞士网格', '东方哲学派·无印留白', '运动诗学派·Whoop 仪表', '日常办公', '代码开发', '设计创意']) {
    assert.match(html, new RegExp(`<strong[^>]*>${phrase}</strong>`));
  }
  assert.match(html, /<blockquote/);
});

test('Obsidian图片找到库附件并内嵌，缺失及重名报错', () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'wechat-vault-'));
  fs.mkdirSync(path.join(dir, '附件'));
  fs.writeFileSync(path.join(dir, '附件', '图.png'), Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+aWQAAAABJRU5ErkJggg==', 'base64'));
  const input = path.join(dir, '文章.md');
  fs.writeFileSync(input, '![[图.png]]');
  const imageHtml = convert(input, { vault: dir }).html;
  assert.match(imageHtml, /src="data:image\/png;base64,/);
  assert.match(imageHtml, /border-radius:6px/);
  assert.doesNotMatch(imageHtml, />图\.png</);
  fs.mkdirSync(path.join(dir, '另一个'));
  fs.copyFileSync(path.join(dir, '附件', '图.png'), path.join(dir, '另一个', '图.png'));
  assert.throws(() => convert(input, { vault: dir }), /不唯一/);
  fs.writeFileSync(input, '![[不存在.png]]');
  assert.throws(() => convert(input, { vault: dir }), /找不到图片/);
});

test('Obsidian语法转换保护代码，HTML脚本不执行', () => {
  const warnings = [];
  const normalized = normalizeObsidian('[[笔记|名称]]\n> [!note] 提示\n%%隐藏%%\n`[[代码]]`\n```md\n![[代码.png]]\n```', warnings);
  assert.match(normalized, /名称\n> \*\*提示\*\*/);
  assert.doesNotMatch(normalized, /隐藏/);
  assert.match(normalized, /`\[\[代码\]\]`/);
  assert.match(normalized, /!\[\[代码.png\]\]/);
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'wechat-safe-'));
  const input = path.join(dir, '文章.md');
  fs.writeFileSync(input, '<script>alert(1)</script>');
  assert.doesNotMatch(convert(input, { theme: '雾蓝气泡' }).html, /<script>/);
  assert.match(preview('<p>正文</p>', '<测试>', []), /&lt;测试&gt;/);
});

test('列表及段落行内代码统一文本尺寸且无虚线边框，正文英文不加下划虚线且不自动加粗，围栏代码与URL保持原样', () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'wechat-inline-'));
  const input = path.join(dir, '文章.md');
  fs.writeFileSync(input, '- **Schema：工作规范。**本文写进 `AGENTS.md`。\n\n用 WorkBuddy 搭配 `huashu-design` 输出 `_design` 目录，可用 `[[笔记名]]`，安装到[官网](https://example.com/path)。\n\n```js\nconst WorkBuddy = 1;\n```');
  const html = convert(input, { theme: '雾蓝气泡' }).html;
  assert.doesNotMatch(html, /\*\*Schema|font-size:0.86em|<strong[^>]*>WorkBuddy/);
  for (const term of ['AGENTS.md', 'huashu-design', '_design', '[[笔记名]]']) {
    const node = [...html.matchAll(/<code style="([^"]*)">([^<]*)<\/code>/g)].find(match => match[2] === term);
    assert.ok(node, term);
    assert.match(node[1], /background-color:#e9f1f8;border:none;border-radius:3px;/);
    assert.doesNotMatch(node[1], /dashed/);
    assert.match(node[1], /line-height:inherit;vertical-align:baseline/);
  }
  assert.doesNotMatch(html, /border-bottom:1\.5px dashed #7ec8ff/);
  assert.match(html, /用 WorkBuddy 搭配/);
  assert.match(html, /安装到官网。/);
  assert.doesNotMatch(html, /<a\b|&<strong/);
  assert.match(html, /<section[^>]*font-size:15px;line-height:28.5px[^>]*>•&nbsp;Schema/);
  assert.match(html, /<code[^>]*font-size:13px;line-height:1.7/);
});
