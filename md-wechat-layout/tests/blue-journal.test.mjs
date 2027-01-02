import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { convert, preview } from '../scripts/render.mjs';

function article(t, source) {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'blue-journal-'));
  t.after(() => fs.rmSync(dir, { recursive: true, force: true }));
  const input = path.join(dir, '文章.md');
  fs.writeFileSync(input, source);
  return input;
}

test('晴蓝手记恢复自适应图片，用对称固定内边距，保留原图内容', t => {
  const input = article(t, '![[图.png]]');
  const bytes = Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+aWQAAAABJRU5ErkJggg==', 'base64');
  const filename = path.join(path.dirname(input), '图.png');
  fs.writeFileSync(filename, bytes);
  const html = convert(input, { theme: '晴蓝手记' }).html;
  assert.match(html, /<section[^>]*margin:28.5px 0;width:100%;padding:0 32px;box-sizing:border-box;text-align:center;[^>]*><img/);
  assert.match(html, /<img[^>]*style="[^"]*width:auto;height:auto;max-width:100%;margin:0 auto/);
  assert.match(html, /<img[^>]*display:inline-block;vertical-align:middle/);
  assert.doesNotMatch(html, /<p[^>]*text-align:left[^>]*><img/);
  assert.match(html, /border-radius:6px/);
  assert.match(html, /box-shadow:/);
  assert.ok(html.includes(bytes.toString('base64')));
  assert.deepEqual(fs.readFileSync(filename), bytes);
  assert.doesNotMatch(html, /max-width:92%|padding:0 4%/);
  assert.doesNotMatch(convert(input, { theme: '雾蓝气泡' }).html, /padding:0 32px/);
  fs.writeFileSync(input, '![[图.png]]\n\n![[图.png]]');
  const gallery = convert(input, { theme: '晴蓝手记' }).html;
  assert.equal((gallery.match(/width:100%;padding:0 32px;box-sizing:border-box/g) || []).length, 2);
  fs.writeFileSync(input, '图片前\n![[图.png]]\n图片后');
  const mixed = convert(input, { theme: '晴蓝手记' }).html;
  assert.match(mixed, /<span[^>]*margin:1.9em 0;width:100%;padding:0 32px;box-sizing:border-box;[^>]*><img/);
  assert.match(mixed, /图片前/);
  assert.match(mixed, /图片后/);
  assert.equal((mixed.match(/width:100%;padding:0 32px;box-sizing:border-box/g) || []).length, 1);
});

test('晴蓝手记提示词采用蓝色像素风PROMPT卡片，普通代码窗口保留浅蓝Mac标题栏，其他主题保留浅灰栏', t => {
  const input = article(t, '```提示词\n拿出全部本事。\n```\n\n```prompt 《片头》提示词\n第一段提示词。\n\n第二段提示词。\n```\n\n```js\nconst value = 1;\n```');
  const html = convert(input, { theme: '晴蓝手记' }).html;
  assert.equal((html.match(/>PROMPT<\/span>/g) || []).length, 2);
  assert.match(html, /background-color:#1e6fff;color:#ffffff;[^>]*>PROMPT<\/span><span[^>]*>提示词<\/span>/);
  assert.match(html, /background-color:#1e6fff;color:#ffffff;[^>]*>PROMPT<\/span><span[^>]*>《片头》提示词<\/span>/);
  assert.equal((html.match(/>上下滑动 ↕<\/span>/g) || []).length, 2);
  assert.match(html, /border:1px solid #c2e0ff;border-radius:8px;/);
  assert.doesNotMatch(html, /border:1px solid #c2e0ff[^>]*box-shadow:/);
  assert.match(html, /scrollbar-width:none;-ms-overflow-style:none;/);
  assert.match(preview(html, '预览', []), /scrollbar-width:none"\]:{2}-webkit-scrollbar\{display:none/);
  assert.equal((html.match(/background-color:#e1f3ff/g) || []).length, 1);
  assert.match(html, /color:#4c87b3[^>]*>js<\/span>/);
  assert.match(html, /background-color:#ff5f56/);
  assert.match(html, /拿出全部本事。/);
  assert.match(html, /const/);
  assert.doesNotMatch(html, /background-color:#f4f6f5/);
  const expanded = convert(input, { theme: '晴蓝手记', codeMaxHeight: 0 }).html;
  assert.doesNotMatch(expanded, /上下滑动 ↕/);
  for (const theme of ['雾蓝气泡', '薄荷气泡', '青山绿水']) {
    const legacy = convert(input, { theme }).html;
    assert.match(legacy, /background-color:#f4f6f5/);
    assert.doesNotMatch(legacy, /background-color:#e1f3ff|>PROMPT<\/span>/);
  }
});

test('晴蓝手记保留内容和源文，编号分块，只有显式高亮使用晴蓝下划虚线', t => {
  const source = '# 演示标题\n\n普通正文 **黑色粗体** 与 ==跨行也保留的晴蓝虚线重点==。\n\n## 开始实操\n\n段落内容\n\n### 局部细节\n\n## 02 观察结果\n\n> 引用说明\n\n| 项目 | 结果 |\n| --- | --- |\n| 配色 | 蓝色 |\n\n```js\nconst value = 1;\n```';
  const input = article(t, source);
  const { html, theme } = convert(input, { theme: '晴蓝手记' });
  assert.equal(theme, '晴蓝手记');
  assert.equal(fs.readFileSync(input, 'utf8'), source);
  assert.match(html, /<p[^>]*font-size:67.5px;line-height:78.75px[^>]*color:#8dd6ff[^>]*>01<\/p><h2/);
  assert.match(html, /<h2[^>]*>开始实操<\/h2><\/section>/);
  assert.match(html, />END<\/p><h2[^>]*>观察结果<\/h2>/);
  assert.equal((html.match(/<p[^>]*aria-hidden="true"/g) || []).length, 2);
  assert.match(html, /<h3[^>]*><span aria-hidden="true" style="display:inline-block;width:8px;height:8px;background-color:#46b7ff;border-radius:1px;margin:0 8px 2px 0;vertical-align:middle;overflow:hidden;font-size:0;line-height:0;">&nbsp;<\/span>局部细节<\/h3>/);
  assert.match(html, /<strong[^>]*color:#1a1a1a[^>]*>黑色粗体<\/strong>/);
  assert.match(html, /<mark[^>]*background-color:transparent;[^>]*border-bottom:1\.5px dashed #46b7ff;padding-bottom:2px;[^>]*font-size:inherit[^>]*>跨行也保留的晴蓝虚线重点<\/mark>/);
  assert.doesNotMatch(html, /#e8f7ff/);
  assert.match(html, /<p[^>]*font-size:15px;line-height:25.5px/);
  assert.match(html, /<blockquote/);
  assert.match(html, /<hr[^>]*height:2px;[^>]*background-image:radial-gradient\(50% 60% at 50% 50%,#208aff 0%,/);
  assert.match(html, /<table/);
  assert.match(html, /const/);
  assert.doesNotMatch(html, /✧|data-line=|<style|<script|#ddf7cb|#1e6b5a|#2fbf9b/);
  assert.match(preview(html, '蓝色预览', []), /<article id="content">/);
});

test('别名一致、重复渲染重置编号、格式化标题与多级标题内容完整', t => {
  const input = article(t, '## **第一节**\n\n## `第二节`\n\n### 不编号\n\n## 03、 最后一节');
  const expected = convert(input, { theme: '晴蓝手记' }).html;
  for (const theme of ['blue-journal', '洛洛蓝', '晴蓝手记']) {
    assert.equal(convert(input, { theme }).html, expected);
  }
  assert.equal((expected.match(/<p[^>]*aria-hidden="true"/g) || []).length, 3);
  assert.match(expected, />02<\/p><h2[^>]*><code[^>]*background-color:#f0f7fa;border:none;border-radius:3px;[^>]*>第二节<\/code><\/h2>/);
  assert.match(expected, />END<\/p><h2[^>]*>最后一节<\/h2>/);
  assert.match(expected, /<h3[^>]*><span aria-hidden="true" style="display:inline-block;width:8px;height:8px;background-color:#46b7ff;[^>]*>&nbsp;<\/span>不编号<\/h3>/);
  for (const fontSize of [12, 18, 24]) {
    const html = convert(input, { theme: '晴蓝手记', fontSize }).html;
    assert.match(html, new RegExp(`font-size:${fontSize * 4.5}px;line-height:${fontSize * 5.25}px`));
  }
});

test('最后一节自动标小号END，标题和章节顺序保留，高亮改为晴蓝下划虚线', t => {
  const input = article(t, '## 第一节\n\n==重点==\n\n## 09 **收尾**\n\n### 补充细节');
  const source = fs.readFileSync(input, 'utf8');
  const html = convert(input, { theme: '晴蓝手记' });
  const rendered = html.html;
  assert.match(rendered, />01<\/p><h2/);
  assert.match(rendered, />END<\/p><h2[^>]*><strong[^>]*>收尾<\/strong><\/h2>/);
  assert.doesNotMatch(rendered, />09<\/p>|>02<\/p>/);
  assert.equal((rendered.match(/>END<\/p>/g) || []).length, 1);
  assert.equal(fs.readFileSync(input, 'utf8'), source);
  const numberColor = rendered.match(/<p[^>]*aria-hidden="true"[^>]*color:(#[0-9a-f]{6})/)[1];
  const highlightBorder = rendered.match(/<mark[^>]*border-bottom:1\.5px dashed (#[0-9a-f]{6})/)[1];
  assert.equal(highlightBorder, '#46b7ff');
  assert.equal(numberColor, '#8dd6ff');
  assert.match(rendered, /<mark[^>]*background-color:transparent;/);
  assert.match(rendered, /<p[^>]*font-size:67.5px;line-height:78.75px[^>]*>01<\/p>/);
  assert.match(rendered, /<p[^>]*font-size:56.25px;line-height:67.5px[^>]*>END<\/p>/);
  for (const fontSize of [12, 18, 24]) {
    const resized = convert(input, { theme: '晴蓝手记', fontSize }).html;
    assert.match(resized, new RegExp(`<p[^>]*font-size:${fontSize * 3.75}px;line-height:${fontSize * 4.5}px[^>]*>END</p>`));
  }
  fs.writeFileSync(input, '## 只有一节');
  assert.match(convert(input, { theme: '晴蓝手记' }).html, />END<\/p><h2[^>]*>只有一节/);
  fs.writeFileSync(input, '正文\n\n### 只有三级标题');
  assert.doesNotMatch(convert(input, { theme: '晴蓝手记' }).html, />END<\/p>/);
  fs.writeFileSync(input, source);
  for (const theme of ['雾蓝气泡', '薄荷气泡', '青山绿水']) {
    assert.doesNotMatch(convert(input, { theme }).html, />END<\/p>/);
  }
});

test('旧主题继续不自动编号，普通加粗不产生高亮', t => {
  const input = article(t, '## 开始\n\n**只加粗**');
  assert.equal(convert(input).theme, '晴蓝手记');
  for (const theme of ['雾蓝气泡', '薄荷气泡', '青山绿水']) {
    const html = convert(input, { theme }).html;
    assert.doesNotMatch(html, /aria-hidden="true"|>01<|#8dd6ff|#e8f7ff/);
  }
  const h3Input = article(t, '### 三级标题测试');
  assert.match(convert(h3Input, { theme: '晴蓝手记' }).html, /<h3[^>]*><span aria-hidden="true" style="display:inline-block;width:8px;height:8px;background-color:#46b7ff;[^>]*>&nbsp;<\/span>三级标题测试<\/h3>/);
  for (const theme of ['雾蓝气泡', '薄荷气泡', '青山绿水']) {
    assert.doesNotMatch(convert(h3Input, { theme }).html, /width:8px;height:8px;background-color:#46b7ff/);
  }
  assert.doesNotMatch(convert(input, { theme: '晴蓝手记' }).html, /<mark/);
});

test('晴蓝手记使用参考微信字体栈与1.7倍正文行高，保留等宽代码', t => {
  const input = article(t, '正文 **强调**\n\n- 列表内容\n\n> 引用内容\n\n```js\nconst x = 1;\n```');
  for (const fontSize of [12, 16, 18, 24]) {
    const html = convert(input, { theme: '晴蓝手记', fontSize }).html;
    assert.match(html, /font-family:&quot;PingFang SC NEW&quot;,system-ui,-apple-system,BlinkMacSystemFont,&quot;Helvetica Neue&quot;,&quot;Hiragino Sans GB&quot;,&quot;Microsoft YaHei UI&quot;,&quot;Microsoft YaHei&quot;,Arial,sans-serif/);
    const lineHeight = Number((fontSize * 1.7).toFixed(2));
    for (const content of ['正文', '列表内容', '引用内容']) {
      assert.match(html, new RegExp(`<(?:p|section)[^>]*font-size:${fontSize}px;line-height:${lineHeight}px[^>]*>[^<]*${content}`));
    }
    assert.match(html, /<code[^>]*font-family:[^;]*(?:Menlo|Consolas|monospace)/);
    assert.doesNotMatch(html, /#91bfe3|#dfedfa|#397bb5/);
  }
});


test('省略主题的API与CLI均使用晴蓝手记，保留其他主题显式选择', t => {
  const source = '## 开始\n\n==浅蓝重点==\n\n## 收尾';
  const input = article(t, source);
  const expected = convert(input, { theme: '晴蓝手记' });
  assert.deepEqual(convert(input), expected);
  assert.equal(expected.theme, '晴蓝手记');
  assert.match(expected.html, /color:#8dd6ff/);
  assert.match(expected.html, /border-bottom:1\.5px dashed #46b7ff/);
  assert.match(expected.html, />01<\/p>/);
  assert.match(expected.html, />END<\/p>/);
  const out = path.join(path.dirname(input), 'export');
  const cli = fileURLToPath(new URL('../scripts/render.mjs', import.meta.url));
  const result = JSON.parse(execFileSync(process.execPath, [cli, input, '--out', out], { encoding: 'utf8' }));
  assert.equal(result.theme, '晴蓝手记');
  assert.equal(fs.readFileSync(result.fragment, 'utf8'), expected.html);
  assert.equal(JSON.parse(fs.readFileSync(result.report, 'utf8')).theme, '晴蓝手记');
  assert.equal(fs.readFileSync(input, 'utf8'), source);
  assert.notEqual(convert(input, { theme: '雾蓝气泡' }).html, expected.html);
});

test('默认正文15px与晴蓝1.7倍行高进入API和CLI，显式字号仍有效', t => {
  const source = '正文 **加粗** 与 ==高亮==。\n\n- 列表内容\n\n> 引用内容\n\n```prompt\n  保留  提示词\n```';
  const input = article(t, source);
  for (const theme of ['晴蓝手记', '雾蓝气泡', '薄荷气泡', '青山绿水']) {
    const html = convert(input, {theme}).html;
    const lineHeight = theme === '晴蓝手记' ? 25.5 : 28.5;
    for (const content of ['正文', '列表内容', '引用内容']) {
      assert.match(html, new RegExp(`<(?:p|section)[^>]*font-size:15px;line-height:${lineHeight}px[^>]*>[^<]*${content}`));
    }
    assert.match(html, /<strong[^>]*font-size:inherit/);
    assert.doesNotMatch(html, /<p[^>]*style="[^"]*;;/);
    assert.match(html, /<code[^>]*font-size:13px;line-height:1.7/);
  }
  assert.match(convert(input, {fontSize:16}).html, /<p[^>]*font-size:16px;line-height:27.2px/);
  const out = path.join(path.dirname(input), 'default-font');
  const cli = fileURLToPath(new URL('../scripts/render.mjs', import.meta.url));
  const result = JSON.parse(execFileSync(process.execPath, [cli, input, '--out', out], {encoding:'utf8'}));
  assert.equal(fs.readFileSync(result.fragment, 'utf8'), convert(input).html);
  assert.equal(fs.readFileSync(input, 'utf8'), source);
});
