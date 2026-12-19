#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
《决战燕京城》站点构建脚本
用法： python3 build.py
读取 content/*.md，输出到仓库根目录 html 页面。
"""
import os
import re
import markdown

ROOT = os.path.dirname(os.path.abspath(__file__))
CONTENT = os.path.join(ROOT, "content")

BOOK = "决战燕京城"
SUBTITLE = "都市悬疑 · 江湖武侠 · 盗墓"

CHAPTER_RE = re.compile(r"^chapter-(\d+)\.md$")


def read(p):
    with open(p, "r", encoding="utf-8") as f:
        return f.read()


def cn_len(text):
    """粗略字数：中文字符 + 英文单词"""
    zh = len(re.findall(r"[\u4e00-\u9fa5]", text))
    en = len(re.findall(r"[A-Za-z]+", text))
    return zh + en


def title_of(md):
    m = re.search(r"^#\s+(.+)$", md, re.M)
    return m.group(1).strip() if m else "未命名"


def body_of(md):
    # 去掉第一个一级标题（页面用 doc-head 渲染）
    return re.sub(r"^#\s+.+\n", "", md, count=1).strip()


def md_to_html(md_text):
    return markdown.markdown(
        md_text,
        extensions=["tables", "fenced_code", "sane_lists", "nl2br"],
    )


HEAD = """<!DOCTYPE html>
<html lang="zh-CN" data-face="song">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta id="themeColor" name="theme-color" content="#e3f1df">
<title>{title}</title>
<link rel="stylesheet" href="assets/style.css?v=3">
<script>
/* 尽早应用偏好，避免闪烁；与锈墟站共用同一组本地设置 */
(function(){{try{{
  var t=localStorage.getItem('xiuxu-theme');
  if(t!=='dark'&&t!=='light')t=window.matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light';
  document.documentElement.setAttribute('data-theme',t);
  var v=parseInt(localStorage.getItem('xiuxu-font-size'),10);
  if(v>=15&&v<=24)document.documentElement.style.setProperty('--reading-size',v+'px');
  var f=localStorage.getItem('yj-face');
  if(f==='hei'||f==='kai'||f==='song')document.documentElement.setAttribute('data-face',f);
}}catch(e){{}}}})();
</script>
</head>
<body>
<div class="progress" id="progress"></div>
<header class="topbar"><div class="inner">
  <a class="bk" href="index.html">{book}</a>
  <div class="tools">
    <a href="index.html" class="tool-btn">目录</a>
    <a href="setting.html" class="tool-btn">设定集</a>
    <button id="fontDec" class="font-btn small" type="button" aria-label="减小字号" title="减小字号">A−</button>
    <button id="fontInc" class="font-btn large" type="button" aria-label="增大字号" title="增大字号">A+</button>
    <button id="faceBtn" class="face-btn" type="button" title="切换字体">宋体</button>
    <button id="themeToggle" class="theme-btn" type="button" aria-label="切换深色或浅色模式" title="切换深浅色"></button>
  </div>
</div></header>
"""

TAIL = """
<script src="assets/app.js?v=2"></script>
</body>
</html>
"""


def chapter_page(no, meta, prev_meta, next_meta):
    pager_prev = (
        f'<a id="prevLink" href="{prev_meta["file"]}">← {prev_meta["short"]}</a>'
        if prev_meta else '<span class="off">← 已是开篇</span>'
    )
    pager_next = (
        f'<a id="nextLink" href="{next_meta["file"]}">{next_meta["short"]} →</a>'
        if next_meta else '<span class="off">敬请期待 →</span>'
    )
    html = HEAD.format(title=f'{meta["title"]} · {BOOK}', book=BOOK)
    html += f"""<div class="wrap">
<div class="doc-head">
  <h1>{meta["title"]}</h1>
  <div class="meta"><span class="tag">第 {no} 章</span><span>{meta["words"]} 字</span><span>{SUBTITLE}</span></div>
</div>
<article class="article">
{meta["html"]}
</article>
<nav class="pager">{pager_prev}{pager_next}</nav>
</div>"""
    html += TAIL
    return html


def setting_page(meta):
    html = HEAD.format(title=f'设定集 · {BOOK}', book=BOOK)
    html += f"""<div class="wrap">
<div class="doc-head">
  <h1>{meta["title"]}</h1>
  <div class="meta"><span class="tag">设定集</span><span>{meta["words"]} 字</span><span>世界观 · 人物 · 分卷 · 伏笔</span></div>
</div>
<article class="article">
{meta["html"]}
</article>
<nav class="pager"><a href="index.html">← 返回目录</a><span class="off"></span></nav>
</div>"""
    html += TAIL
    return html


def build():
    files = sorted(os.listdir(CONTENT))
    chapters = []
    for fn in files:
        m = CHAPTER_RE.match(fn)
        if not m:
            continue
        no = int(m.group(1))
        raw = read(os.path.join(CONTENT, fn))
        t = title_of(raw)
        chapters.append({
            "no": no,
            "file": f"ch{no:02d}.html",
            "title": t,
            "short": t,
            "words": cn_len(body_of(raw)),
            "html": md_to_html(body_of(raw)),
            "raw": raw,
        })
    chapters.sort(key=lambda c: c["no"])
    total_words = sum(c["words"] for c in chapters)

    # 章节页
    for i, c in enumerate(chapters):
        prev_c = chapters[i - 1] if i > 0 else None
        next_c = chapters[i + 1] if i + 1 < len(chapters) else None
        with open(os.path.join(ROOT, c["file"]), "w", encoding="utf-8") as f:
            f.write(chapter_page(c["no"], c, prev_c, next_c))

    # 设定集
    sp = os.path.join(CONTENT, "setting.md")
    setting_meta = None
    if os.path.exists(sp):
        raw = read(sp)
        setting_meta = {
            "title": title_of(raw),
            "words": cn_len(body_of(raw)),
            "html": md_to_html(body_of(raw)),
        }
        with open(os.path.join(ROOT, "setting.html"), "w", encoding="utf-8") as f:
            f.write(setting_page(setting_meta))

    # 首页
    items = "\n".join(
        f'<li><a href="{c["file"]}"><span class="n">{c["no"]:02d}</span>'
        f'<span class="t">{c["title"]}</span><span class="d">{c["words"]} 字</span></a></li>'
        for c in chapters
    )
    latest = chapters[-1]["no"] if chapters else 0
    html = HEAD.format(title=f'{BOOK} · 目录', book=BOOK)
    html += f"""<div class="wrap">
<div class="cover">
  <div class="kicker">连载中</div>
  <h1>{BOOK}</h1>
  <div class="tag">{SUBTITLE}</div>
</div>
<p class="lead">
一个靠<b>吸取别人悲伤</b>修炼的前端程序员，气海被废之后才发现：整个北京城是建在<b>一座大坟</b>上的，而他那家做“医疗 App”的公司，正在给全城的人做气脉体检，一个一个地挑人。
</p>
<div class="toc"><ol>
{items}
</ol></div>
<p class="lead-note">已发布 {latest} 章 · 合计约 {total_words} 字 · <a href="setting.html">设定集</a> · <a href="原文.md">原文</a></p>
<div class="foot">{BOOK} · {SUBTITLE}</div>
</div>"""
    html += TAIL
    with open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8") as f:
        f.write(html)

    # 原文合订
    merged = f"# {BOOK}\n\n"
    if setting_meta:
        merged += "# " + setting_meta["title"] + "\n\n" + body_of(read(sp)) + "\n\n---\n\n"
    for c in chapters:
        merged += c["raw"].strip() + "\n\n---\n\n"
    with open(os.path.join(ROOT, "原文.md"), "w", encoding="utf-8") as f:
        f.write(merged)

    # .nojekyll
    open(os.path.join(ROOT, ".nojekyll"), "w").close()

    print(f"built: {len(chapters)} chapters, {total_words} words")


if __name__ == "__main__":
    build()
