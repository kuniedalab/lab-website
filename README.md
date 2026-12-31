# 國枝研究室ホームページ

- 公開サイト: https://kuniedalab.org/
- 更新画面 (CMS): https://kuniedalab.org/admin2/
- 仕組み: Hugo (Hugo Blox / Bootstrap版テーマ) + GitHub + Cloudflare Pages + Sveltia CMS

`main` ブランチに変更が入ると、Cloudflare Pages が自動でサイトを公開します。

## 守ること

1. **Hugo は 0.145.0 のまま使う。** Cloudflare Pages の環境変数 `HUGO_VERSION` で指定しています。
2. **テーマは更新しない。** テーマ一式は `_vendor/` にあります。`hugo mod get -u` などは実行しないでください。`_vendor/` は直接編集しません。
3. **作業の前に必ずプル(同期)する。** CMS で保存すると `main` に直接コミットされます。
4. **パスワードやトークンをファイルに書かない。** このリポジトリは公開されています。

## 普段の更新 (学生向け)

CMS (`/admin2/`) に GitHub アカウントでログインします。リポジトリへの書き込み権限が必要です。

### ニュース

- 「ニュース(日本語)」または「News (English)」で作成します。
- 日本語版と英語版は別々の記事です。`Article ID` は共通にします。
- 画像は任意です。ファイル名は `featured.jpg` にします。一覧では右側に小さく表示されます。
- 本文の冒頭が、一覧の概要(2行まで)になります。

### メンバー

- CMS では既存メンバーの編集だけができます。新しい人は `content/ja/authors/` に、英名のフォルダと `_index.md` を追加します(英語ページは `content/en/authors/`)。
- 写真のファイル名は `avatar.jpg` にします。
- 論文の著者名は、メンバーの英名と同じ表記にします。

### 画像のサイズ

載せる前に、長辺 2000px 程度に縮小してください。

## 論文の追加

CMS では追加できません。リポジトリの一番上のフォルダで、DOI を指定して実行します (Python 3 だけで動きます)。

```bash
python3 scripts/add_paper.py 10.1038/s41586-026-11365-y
```

日本語版と英語版の `index.md` が作られます。同じ DOI が登録済みなら何もしません。内容を確認してからコミットします。手で追加・修正する場合は、次の項目を書き換えます。

| 項目 | 内容 |
|---|---|
| `title` | 論文タイトル |
| `authors` | 著者名のリスト(名 姓の順) |
| `date` | 発行日。年ごとの区切りと論文番号の順に使います |
| `publication` | 雑誌名・巻・ページ。雑誌名は `*Nature*` のように書きます |
| `doi` | DOI。タイトルのリンク先になります |

サイトは各 `index.md` から作られます。`kunieda.bib` への追記は必要ありません。

注意: 同じフォルダにある `bib2hugoblox.py` は、`kunieda.bib` を使って過去に一括変換するためのものです。`content/*/publication/` に向けて再実行すると、**手で直した内容が上書きされます。**

## 独自に調整した表示

テーマの標準の表示を、次のファイルで上書きしています。

| ファイル | 役割 |
|---|---|
| `assets/scss/custom.scss` | 色、文字、余白、スマホ表示 |
| `layouts/section/publication.html` | 業績ページ (年ごと、論文番号つき) |
| `layouts/partials/views/newsrow.html` | ニュースの一覧 |
| `layouts/partials/views/pubrow.html` | トップページの論文欄 |
| `layouts/authors/list.html` | メンバー個人ページ |
| `layouts/partials/member_news_item.html` | 個人ページのニュース1件 |
| `layouts/partials/member_pub_item.html` | 個人ページの論文1件 |
| `layouts/partials/pub_url.html` | 論文タイトルのリンク先 (DOI、なければ詳細ページ) |
| `data/journal_abbr.yaml` | 雑誌名の略称 (新しい雑誌は1行足す) |
| `layouts/partials/pub_journal.html` | 雑誌名を略称に置き換える |
| `layouts/partials/author_short.html` | トップの著者名を「Kunieda T」形式にする |
| `static/fonts/` | 論文用フォント Source Serif 4 |

姓が2語以上の共著者がいる場合は、`author_short.html` の一覧に追加します。

トップページの表示件数は `content/ja/_index.md` と `content/en/_index.md` の `count` で変えます。

## デザインを直すとき

本番に出す前に、別のブランチで確認します。

```bash
git switch main
git pull
git switch -c 作業名
# 修正してコミット
git push -u origin 作業名
```

Cloudflare Pages の「デプロイ」一覧から、プレビューURLを開きます。URL の直下は本番に転送されるので、`/ja/` を付けて開いてください。

問題がなければ反映します。

```bash
git switch main
git merge 作業名
git push
```

PC で確認する場合は、Hugo extended 0.145.0 を入れて `hugo server` を実行します。

## CMS のログイン (管理者向け)

- ログイン処理は `functions/api/auth/` にあります (Cloudflare Pages Functions)。
- Cloudflare Pages の環境変数 `GITHUB_CLIENT_ID` と `GITHUB_CLIENT_SECRET` に、GitHub の OAuth App の値を設定しています。
- ログインは `https://kuniedalab.org` で開いた CMS だけで使えます。ドメインを変える場合は、`callback.js` の `ALLOWED_ORIGIN` と `static/admin2/config.yml` の `base_url` を直します。
- Sveltia CMS の版: **5.27.1** (2026-12-30 時点の最新版)。版を指定せずに読み込んでいるため、CMS を開くとその時点の最新版が使われます。不具合が出たら、`static/admin2/index.html` の読み込み先を `https://unpkg.com/@sveltia/cms@5.27.1/dist/sveltia-cms.js` にして固定します。

## 困ったとき

- **反映されない:** Cloudflare Pages の「デプロイ」一覧で、ビルドが失敗していないか確認します。
- **表示が崩れた:** 再読み込み (Ctrl+Shift+R / Mac は Cmd+Shift+R) します。直らなければ、デプロイ一覧の過去の版と見比べて、原因の変更を `git revert` で戻します。
- **プッシュで認証エラー:** GitHub のパスワードは使えません。VS Code から GitHub にサインインし直します。
