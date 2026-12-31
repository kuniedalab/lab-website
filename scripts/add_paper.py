#!/usr/bin/env python3
"""DOI から論文ページ (index.md) を日本語版・英語版に作る。

使い方 (リポジトリの一番上のフォルダで):
    python3 scripts/add_paper.py 10.1038/s41586-026-11365-y

追加ライブラリは不要。既にある論文 (同じ DOI やフォルダ) は上書きしない。
"""
import html
import json
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LANGS = ("ja", "en")
SKIP_WORDS = {"a", "an", "the", "of", "in", "on", "and", "for", "to", "with", "from", "by", "is", "are"}


def clean(text):
    """タグや余分な空白を取り除く。"""
    if isinstance(text, list):
        text = text[0] if text else ""
    text = re.sub(r"<[^>]+>", "", html.unescape(str(text or "")))
    return " ".join(text.split())


def fetch(doi):
    req = urllib.request.Request(
        "https://doi.org/" + urllib.parse.quote(doi),
        headers={"Accept": "application/vnd.citationstyles.csl+json"},
    )
    with urllib.request.urlopen(req, timeout=30) as res:
        return json.load(res)


def author_names(data):
    names = []
    for a in data.get("author", []):
        name = clean(" ".join(filter(None, [a.get("given"), a.get("family")])))
        name = name or clean(a.get("literal") or a.get("name"))
        if name:
            names.append(name)
    return names


def pub_date(data):
    for key in ("published-online", "published", "issued"):
        parts = (data.get(key) or {}).get("date-parts") or [[None]]
        p = parts[0]
        if p and p[0]:
            y, m, d = (list(p) + [1, 1])[:3]
            return "%04d-%02d-%02d" % (int(y), int(m), int(d))
    raise ValueError("発行日が取得できません")


def publication(data):
    journal = clean(data.get("container-title"))
    if not journal:
        # プレプリントなど
        inst = data.get("institution") or []
        if isinstance(inst, dict):
            inst = [inst]
        journal = clean(inst[0].get("name") if inst else data.get("publisher"))
    volume = clean(data.get("volume"))
    issue = clean(data.get("issue"))
    pages = clean(data.get("page") or data.get("article-number"))
    parts = ["*%s*" % journal] if journal else []
    if volume:
        parts.append("**%s**" % volume + ("(%s)" % issue if issue else ""))
    if pages:
        parts.append(pages)
    return ", ".join(parts)


def make_slug(data, title, year):
    authors = data.get("author") or [{}]
    family = authors[0].get("family") or authors[0].get("literal") or "paper"
    words = [w for w in re.findall(r"[a-z0-9]+", title.lower()) if w not in SKIP_WORDS]
    base = re.sub(r"[^a-z0-9]", "", family.split()[-1].lower()) or "paper"
    return base + "".join(words[:3]) + year


def make_page(doi, data):
    title = clean(data.get("title"))
    authors = author_names(data)
    if not title or not authors:
        raise ValueError("タイトルか著者が取得できません")
    date = pub_date(data)
    q = lambda s: json.dumps(s, ensure_ascii=False)
    lines = ["---", "title: " + q(title), "authors:"]
    lines += ["  - " + q(a) for a in authors]
    lines += [
        "date: " + date,
        "publication_types:",
        '  - "article-journal"',
        "publication: " + q(publication(data)),
        "doi: " + q(doi),
    ]
    abstract = re.sub(r"^Abstract\s*", "", clean(data.get("abstract")))
    if abstract:
        lines.append("abstract: " + q(abstract))
    lines += ["draft: false", "featured: false", "---", ""]
    return make_slug(data, title, date[:4]), "\n".join(lines), authors


def has_doi(folder, doi):
    pattern = re.compile(r'^doi:\s*["\']?%s["\']?\s*$' % re.escape(doi), re.I | re.M)
    return any(pattern.search(p.read_text(encoding="utf-8")) for p in folder.glob("*/index.md"))


def add(doi):
    doi = re.sub(r"^(https?://(dx\.)?doi\.org/|doi:)", "", doi.strip(), flags=re.I)
    slug, page, authors = make_page(doi, fetch(doi))
    for lang in LANGS:
        folder = ROOT / "content" / lang / "publication"
        target = folder / slug / "index.md"
        if not folder.is_dir():
            raise ValueError("フォルダがありません: %s" % folder)
        if has_doi(folder, doi) or target.exists():
            print("  [%s] 登録済みのため何もしません: %s" % (lang, doi))
            continue
        target.parent.mkdir()
        target.write_text(page, encoding="utf-8")
        print("  [%s] 作成: %s" % (lang, target.relative_to(ROOT)))
    print("  著者: " + ", ".join(authors))


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    failed = False
    for doi in sys.argv[1:]:
        print(doi)
        try:
            add(doi)
        except Exception as e:
            failed = True
            print("  失敗: %s" % e)
    print("内容 (特に著者名の表記と雑誌名) を確認してから、コミットしてください。")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
