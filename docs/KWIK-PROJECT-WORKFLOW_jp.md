# Kwik プロジェクトのワークフロー — 1つのリポジトリから5冊の本

> このページは [`KWIK-PROJECT-WORKFLOW.md`](KWIK-PROJECT-WORKFLOW.md) の日本語版です。
> **コードブロックは英語版と1文字も変えていません** — コマンド、パス、ゲート出力、そして
> §9 のプロンプトまで。プロンプトはエージェントにそのまま貼るものなので、翻訳すると
> 「実際には実行していないプロンプト」を説明することになるからです。翻訳しているのは本文だけです。

![5冊の本から1ページずつ](figures/book-thumbnails.jpg)

*各ブックから実際にレンダーされた1ページを、§9 で作る順に並べています：`biscuit`（10ページ）·
`biscuit_sprites`（5）· `biscuit_design`（17）· `biscuit-video`（11）· `biscuit-video-cropped`（9）。
各画像が何なのか（frame proof／レイヤーPNGの合成／Simulator のキャプチャ）は §9 の各節に書いて
あり、どのタイルも `docs/figures/make_book_outputs.py` で再生成できます。*

`biscuit-comes-home` がどう作られているか、そして同じものをゼロからどう作るか。次の4つに
順番に答えます。**5冊の本が何のためか**、**それを作る7つのステージ**、**AI エージェントが
`kwik` CLI と `guaardvark` バックエンドをどう使うか**、そして同じパターンで作る人向けに
**どの順で、どのプロンプトを貼るか**（§9）— それぞれ、実際に出力されたページ付きで。

ここに書いてあることは、すべてこのリポジトリで実行したコマンドです。詳細が別の文書にある
場合は、繰り返さずにそこへリンクします。

![5冊のパイプライン](figures/kwik-project-workflow.png)

*`figures/kwik-project-workflow.png`。`docs/figures/make_workflow_diagram.py` で再生成。*

同じパイプラインの Mermaid ソース。GitHub や Mermaid 対応のエディタではこちらが描画され、
ステージを変えたときはこちらを編集します（ラベルはパスそのものなので翻訳していません）:

```mermaid
%%{init: {"theme": "base", "themeVariables": {
  "fontFamily": "Helvetica, Arial, sans-serif", "fontSize": "15px",
  "primaryColor": "#ffffff", "primaryTextColor": "#201a14",
  "primaryBorderColor": "#555555", "lineColor": "#8f8676",
  "clusterBkg": "#fbf8f1", "clusterBorder": "#d9d0bd"
}, "flowchart": {"curve": "basis", "nodeSpacing": 28, "rankSpacing": 42, "wrappingWidth": 430, "padding": 14}}}%%
flowchart TD
  S["<b>1 · SOURCES</b> — authored, text only<br/>book.fountain · the book's text<br/>book.video.yaml · motion spec<br/>sheets.yaml · frames + views<br/>_sprites/** · one PNG per pose"]

  P["<b>2 · PAGE AUTHORING</b> — three routes to page.layers.yaml<br/>fountain2pages.py → 10 story pages<br/>sprites_book.py → 5 catalogue pages<br/>design_build.sh → 17 pages, via the kwik CLI<br/>video_stories.py → 10 video pages, 9 cropped"]

  Y["<b>page.layers.yaml</b> — layer x/y/w/h, PSD px, layer centres<br/>the ONLY source of truth for geometry"]

  A["<b>3 · ART</b> — guaardvark renders; the page only names what it wants<br/>render_pages.py · cast-free plates<br/>render_layered.py · stills + props<br/>mud_overlay.py · composite what the model refuses<br/>upscale_plates.py · the bleed's large source"]

  M["<b>4 · ASSEMBLY</b> — deterministic, no model<br/>create_layered_psd.py · PSD + keyed PNGs<br/>layers2lua.py · Lua + assets + index.lua<br/>psd_thumbnails.py · panel previews<br/>frame_proof.py · 480x320 proof per page"]

  G["<b>5 · GATES</b> — a claim without a number is not a result<br/>asset_gate.py · installed PNG = source PNG<br/>overscan_check.py · bleed is a crop<br/>build_book.sh --check · all files agree<br/>kwik asset check · model.lua consistent"]

  subgraph BOOKS["<b>6 · THE FIVE BOOKS</b> — Solar2D/App/&lt;book&gt;, chosen by env.book"]
    direction LR
    B1["biscuit<br/>10 pages · story"]
    B2["biscuit_sprites<br/>5 pages · still catalogue"]
    B3["biscuit_design<br/>17 pages · class bench"]
    B4["biscuit-video<br/>11 pages · full-canvas takes"]
    B5["biscuit-video-cropped<br/>9 pages · per-character crops"]
  end

  AGENT["<b>AGENT LOOP</b> — drives steps 2-5<br/>read → measure → change one layer → gate → report"]

  S --> P --> Y --> A --> M --> G
  G --> B1
  G --> B2
  G --> B3
  G --> B4
  G --> B5
  AGENT -.-> Y
  AGENT -.-> G

  classDef src fill:#ffffff,stroke:#3b6ea5,stroke-width:2px,color:#201a14
  classDef page fill:#fcfaf4,stroke:#7a4fb5,stroke-width:2px,color:#201a14
  classDef yaml fill:#fcfaf4,stroke:#7a4fb5,stroke-width:3px,color:#201a14
  classDef art fill:#ffffff,stroke:#a8602a,stroke-width:2px,color:#201a14
  classDef asm fill:#fafcf8,stroke:#1f7a5c,stroke-width:2px,color:#201a14
  classDef gate fill:#fdf8f6,stroke:#a33b3b,stroke-width:2px,color:#201a14
  classDef book fill:#fafafa,stroke:#555555,stroke-width:2px,color:#201a14
  classDef agent fill:#ffffff,stroke:#2a6f8f,stroke-width:2px,color:#201a14

  class S src
  class P page
  class Y yaml
  class A art
  class M asm
  class G gate
  class B1,B2,B3,B4,B5 book
  class AGENT agent
```
---

## 1. 5冊の本

1つのプロジェクト、1つの Solar2D アプリ、5冊の Kwik ブック。互いのバージョン違いではなく、
それぞれ別のことを証明します。そして4冊は生成物です。

| ブック | 役割 | ページ | 生成するもの | ゲート |
|---|---|---|---|---|
| `biscuit` | 物語そのもの | 10 | `Scripts/fountain2pages.py` → `create_layered_psd.py` → `layers2lua.py` | `Scripts/build_book.sh --check` |
| `biscuit_sprites` | 物語が舞台化しうる全スチルのカタログ | 5 | `Scripts/sprites_book.py`（組み立ては同じ） | `Scripts/build_sprites_book.sh --check` |
| `biscuit_design` | エンジンのベンチ: Kwik クラスとシート契約ごとに1ページ | 17 | `Scripts/design_build.sh` が **kwik CLI** を駆動 | `design_media.py --check`、`design_sheets.py --check`、`kwik asset check` |
| `biscuit-video` | 同じ10ページをクリップに。フルキャンバス、1ページ1テイク | 11 | `Scripts/video_stories.py` | `video_stories.py --check` |
| `biscuit-video-cropped` | 同じテイクをキャラクターごとのボックスに切り出したもの | 9 | `Scripts/video_stories.py`（`emit_cropped_book`） | 同じゲート |

この表から2つの原則が出てきます。リポジトリの形のほとんどはこの2つで説明できます。

- **手書きの文章を持つのは物語の本だけです。** `Scripts/book.fountain` が本を書く場所で、
  ページのモデル・ジオメトリ・アート・PSD・Lua・アセットはすべてそこから導かれます。
  `biscuit_sprites` はスチル素材ライブラリから、`biscuit-video*` は手書きの
  `book.video.yaml` から、`biscuit_design` は `sheets.yaml` と CLI スクリプトから。
  リポジトリの他のどこも、同じことを二度書いていません。
- **本はアートのフォルダではありません。** ページごとの `<page>.lua`、
  `components/<page>/layers/*.lua`、`assets/images/<page>/<layer>.png` — 一致していなければ
  ならない3つの成果物です。`Scripts/layers2lua.py` が1つの YAML から3つとも書き、
  `Scripts/asset_gate.py` が「まだ一致している」ことを証明します。

## 2. ディスク上の本の形

```
Photoshop/<book>/<page>/page.layers.yaml   authored geometry: layer x/y/w/h, PSD px, layer centres
Photoshop/<book>/<page>/page.psd           the Photoshop-track artifact
Photoshop/<book>/<page>/png/<layer>.png    keyed layer pixels, one file per layer
Solar2D/App/<book>/index.lua               the scene list
Solar2D/App/<book>/<page>.lua              the scene: layers, commands, onInit
Solar2D/App/<book>/components/<page>/layers/*.lua
Solar2D/App/<book>/assets/images/<page>/*.png      what the Simulator loads
```
噛みついてくるのはジオメトリ契約のほうです。**`layerProps` は4倍空間の PSD ピクセル、
`x`/`y` はレイヤーの中心、そして `xScale`/`yScale` は決して現れてはいけません**
（エンジンがスケールを 0.25 に丸めるため、かつて10通りの小道具の組み合わせが同じ絵になった
原因がこれです）。詳しくは [`PIPELINE.md`](PIPELINE.md) の「Geometry contract」を参照。

ブックの切り替えは `Solar2D/main.lua` の1行です。

```lua
env.book = "biscuit_sprites"     -- Solar2D/App/<book>
env.page = "ellie"               -- one of that book's pages
```
## 3. ゼロから、7つのステージ

### ステージ0 — 前提（1回だけ）

```bash
# the Kwik CLI and the engine it drives
kwik version && kwik doctor

# the Python side: yaml, pillow, psd-tools
uv venv .venv && uv pip install --python .venv/bin/python pyyaml pillow psd-tools

# the art backend (Guaardvark) — must answer before any render
curl -s http://127.0.0.1:5055/api/health    # {"status":"ok",...}
guaardvark health
```
このリポジトリのコマンドはすべて `.venv/bin/python` で実行します。システムの `python3` は
使いません。ここでは `yaml` が入っておらず、黙ってそちらに落ちたレンダーは最初のページで
失敗するからです。

### ステージ1 — プロジェクトの雛形

```bash
kwik new biscuit-comes-home --dir /Users/ymmtny/workspace/kwik/biscuit-comes-home
```
`kwik new` は Solar2D プロジェクトを作り、サンプル画像と同梱のエクスポーターを削除し、
`kwik5-plugin` を `Solar2D/lua_modules/` にインストールします。実際の出力は
[`KWIK-CLI-EXAMPLES.md`](KWIK-CLI-EXAMPLES.md) の「Scaffold a project」にあります。

ブックのルートを決める場所は `Scripts/paths.py` の1か所だけです。

```python
BOOK = os.environ.get("KWIK_BOOK") or "biscuit"     # KWIK_BOOK=biscuit_sprites …
PAGES_DIR = …/Photoshop/<BOOK>        BOOK_DIR = …/Solar2D/App/<BOOK>
```
この変数が1つあるおかげで、同じ3つの変換が2冊の本を作れます。

### ステージ2 — ソースを書く（テキストのみ）

| ファイル | 持っているもの |
|---|---|
| `Scripts/book.fountain` | ページめくりごとに1シーン: 見出し、タグ（`@ellie @biscuit @dad @meadow`）、アクション行、キャプション、ページコメント内の `plate:` |
| `Scripts/book.video.yaml` | ストーリーごと: 長さ、カメラ、モーション、クロマ・ショット、`cropped_book` 設定 |
| `Photoshop/biscuit_design/sheets.yaml` | フレームサイズ、グリッド、キャラクターごとのビュー一覧 |

真似する価値のある慣習は、どれも失敗から学んだものです。

- **アクション行が絵の指示書です。** 同一性は `@tags` からしか入りません。キャストの説明は
  `Scripts/fountain2pages.py`（`CAST`）にあり、1回だけ書けば済みます。
- **どのページにも `plate:` のカメラを持たせます。** 同じ場所の2ページは、これが無いと
  バイト単位で同じ絵になります — レンダーは決定的なので、設定の共有は絵の共有です。
- **場面ではなく体を名指すこと。** ポーズもプレートもテキストから生成され、テキストが名指した
  物体は描き込まれます。「小さな仔犬と遊ぶ」は二匹目の仔犬を、「石の流しの上で」は自分の
  流しを描きました。スチルは体だけを説明しなければなりません。
- **場所にキャラクターの名前を付けないこと。** 空の寝室は、*Ellie's Bedroom* を
  *Farmhouse Bedroom at Night* に変えるまで少女を描き続けました。

### ステージ3 — ソースを `page.layers.yaml` にする

3通りあります。本の目的で選びます。

```bash
# a) the story book: Fountain → model + YAML + audios
.venv/bin/python Scripts/fountain2pages.py
.venv/bin/python Scripts/fountain2pages.py --check        # gate: nothing stale

# b) the catalogue: still library → 5 pages, no Python edit per page
KWIK_BOOK=biscuit_sprites .venv/bin/python Scripts/sprites_book.py

# c) the design bench: the kwik CLI, because those pages need classes the YAML cannot express
Scripts/design_build.sh                 # or: Scripts/design_build.sh group text
```
`fountain2pages.py` と `sprites_book.py` は YAML を書き、`design_build.sh` はレイヤーごとに
`kwik layer add` / `kwik layer set` / `kwik command add` を呼びます。ベンチは画像ジオメトリでは
なく Lua テーブルとして存在する `sprite`、`sync`、`animation` のプロパティを運ぶ必要がある
からです。

**ジオメトリの正は YAML で、ジェネレータはそれを読み返します。** だからページ自身の選択 —
名指したスチル、`flip:`、小道具のレイヤー — が再生成を生き延びます。ジェネレータがパスを
直書きすると、その選択は黙って打ち消されます（このリポジトリは直されるまで、まさにそれを
やっていました）。

### ステージ4 — Guaardvark でアートを作る

ページが欲しいものを名指し、スクリプトがプロンプトを送って結果をインストールします。

```bash
# cast-free plates for layered pages (subject_ids [] + figure negatives, automatically)
.venv/bin/python Scripts/render_pages.py p2 p3 p5 p6 p7 p8 --force

# stills and props, on the flat backdrop the compositor keys out
.venv/bin/python Scripts/render_layered.py --poses biscuit:sleeping ellie:crouching --force
.venv/bin/python Scripts/render_layered.py --props mud-pool

# a pass the model refuses to draw (a filthy puppy) — composite it instead
.venv/bin/python Scripts/mud_overlay.py \
    --base Photoshop/biscuit/_sprites/biscuit/sitting.png \
    --mud  Photoshop/biscuit/_sprites/props/mud-pool.png \
    --out  Photoshop/biscuit/_sprites/biscuit/muddy.png

# the bleed: enlarge once, then crop both sizes out of the same file
.venv/bin/python Scripts/upscale_plates.py p4
```
レンダーにお金を払う前に、ページが実際に何を送るのかを確認します。

```bash
.venv/bin/python -c "import sys;sys.path.insert(0,'Scripts');import render_pages as r;print(r.parse_model('p4'))"
```
### ステージ5 — 決定的に組み立てる

```bash
.venv/bin/python Scripts/create_layered_psd.py Photoshop/biscuit/p4/page.layers.yaml
.venv/bin/python Scripts/layers2lua.py p4
.venv/bin/python Scripts/psd_thumbnails.py
.venv/bin/python Scripts/frame_proof.py p4
```
すべてを順番に、ゲート込みで: `Scripts/build_book.sh`（`--check` は検証のみ）。
カタログも同じコマンドで、ブックだけが違います: `Scripts/build_sprites_book.sh`。

### ステージ6 — 証明する

```bash
Scripts/build_book.sh --check          # 9 steps: sources, PSDs, Lua, assets, geometry, audio, video
Scripts/build_sprites_book.sh --check  # 4 steps for the catalogue
.venv/bin/python Scripts/asset_gate.py      # installed PNG == source PNG, every layer
.venv/bin/python Scripts/overscan_check.py  # the bleed is a crop, never a reflection
kwik asset check                            # model.lua consistent with code and files
```
緑の実行は形容詞ではなく数を出します — `ok: 10/10 pages, 47/47 layer images match`。
ステップ5は `frame_proof.py --all --check` で、証明画像をメモリ上に描いて `docs/evidence/` と差分を
取ります。古い `frame_*`／`final_*` は黙って書き直されるのではなく、ゲートを失敗させます
（`evidence check FAILED — 1 stale or missing proof(s)`）。

### ステージ7 — 動かして見る

```bash
kwik run . --skin kwikEditorLandscape      # 960×590 landscape window
kwik screenshot                            # -> .kwik/logs/screenshot.png
```
`screenshot` は、動いている Simulator が表示しているページを撮ります。つまり
`Solar2D/main.lua` の `env.page` です。先にそこでブックとページを指定してから撮ってください。

ページが*描画される*ことを証明するのはスクリーンショットだけです。緑のアセットゲートは
「ピクセルが正しいピクセルである」ことしか証明しません。デザイン本の `sprite` ベンチが
その教訓です。メタデータは正しいのに、キャプチャは真っ黒でした。

---

## 4. `kwik` CLI の使い方

CLI は Kwik シーンの正規の書き手です。このリポジトリでは2通りに使います。

**本全体の生成（ベンチ）。** `Scripts/design_build.sh` はレイヤーごとに CLI を呼んで17ページを
作ります。壊して学んだ2つの規則があります。

- すべての `layer add` に明示的な `--x --y --size` を付けます。付けないとレイヤーは最初の
  空きセルにタイル状に配置されます。
- すべての `command add` に、`kwik help command <verb>` の**完全な**パラメータオブジェクトを
  渡します。そうしないと生成器が位置引数の空欄を書き、Lua の構文エラーで本全体が起動時に
  落ちます。

```bash
kw layer add "$name" --pages "$page" --x "$x" --y "$y" --size "$size" --force "$@" >/dev/null
kwik layer add card --pages "$page" --force --layer "$SRC/templates/shared_image.lua"
```
**検証と実行（どのブックでも）。**

```bash
kwik asset check                          # the gate; checks the book the project is pointed at
kwik page                                 # list every book in the project and its pages
kwik run . --skin kwikEditorLandscape     # engine
kwik screenshot                           # -> .kwik/logs/screenshot.png
```
`run`、`screenshot`、`asset check` の前に、`Solar2D/main.lua` の `env.book` / `env.page` を
設定してください。この CLI ビルドはそれらに `--book` フラグを取りません。

**テーブル値のプロパティはフラグではなくファイルで入れます。** `sequenceData`、`members`、
`from`/`to`、`color` といったテーブルは、チェックイン済みの Lua からまるごと
`--layer <file>@<class>` でコピーします。`kwik layer set` はスカラーしか書きません。

**このリポジトリが CLI を使わない対象:** 物語の本とカタログです。ジオメトリは YAML にあり、
`Scripts/layers2lua.py` が CLI と同じ3つの成果物（`<page>.lua`、
`components/…/layers/*.lua`、`assets/images/…`）をヘッドレスで出力します。これは意図した
取引です。CLI は差分を取れませんが、YAML は取れます。クラス固有のプロパティに YAML の等価物が
無いときは CLI を、ページがデータであるときは生成器を使ってください。

## 5. `guaardvark`（アート・バックエンド）の使い方

バックエンドは `127.0.0.1:5055` のローカル HTTP サービスです。スクリプトが話すのは2つの
エンドポイントで、CLI はその周辺のすべてに使います。

```bash
G="guaardvark -s http://localhost:5055"
$G health                                    # is the stack up, which plugins are loaded
$G plugins list                              # what can render (image, video, upscale)
$G images generate -f prompt.txt -m zimage-turbo -W 768 -H 768 --style artistic   # one batch
$G images status ImageBatch_10-26-2026_021342_030   # running 1 / 8 -> completed; poll, don't sleep
$G upscale image plate.png --model RealESRGAN_x4plus --scale 1.4458
$G api routes                                # discover endpoints the CLI does not wrap
$G api request GET /api/batch-image/models   # escape hatch
```
`images generate` が返すのはバッチ id だけで、他に役に立つものはありません。絵そのものは
`images status` が `completed` と言ったあとに、バッチの `output_dir` から読みます。

スクリプトが依存している契約:

```
POST /api/batch-image/generate/prompts
  { prompts: [one], model, style, width, height, auto_enhance: false,
    negative_prompt, subject_ids: [], display_name }
  → { data: { batch_id, parameters: {width, height, model, style, …} } }

GET  /api/batch-image/status/<batch_id>       # → status: running | completed | failed, output_dir
```
API の形より大事な性質が3つあります。

- **レンダーは決定的です。** 同じプロンプトと同じシード無しの設定なら、バイト単位で同じ画像に
  なります。だから設定を共有する2ページは `View:` 行で違いを作らなければならないし、承認済み
  のプレートはコミットしなければなりません。再レンダーは更新ではなく変更です。
- **原本は残ります。** すべてのバッチは
  `~/GitHub/guaardvark/data/uploads/Images/ImageBatch_<stamp>/images/` に落ちます。悪い
  再レンダーのあとで以前のプレートを復元できるのはこれのおかげです（`art/bg.png` の git 履歴
  がもう1つの手です）。
- **`subject_ids` はスタイルに対して不活性です。** キャラクターの LoRA id を送っても同一性は
  固定されず、絵も変わりません。同一性はプロンプトのテキストから来ます。キャスト抜きの
  プレートは `subject_ids: []` と人物のネガティブを送らなければなりません。そうしないと
  キャストがプレートに描かれ、すべてのスプライトが既にそこにいる人物を複製します。

## 6. AI エージェントと作業する

エージェントが役に立つのは、パイプラインが機械的で、ゲートが安く回せるからです。危険なのは
きっかり2点です。**文章を信じる**ことと、**数をでっち上げる**こと。このリポジトリの8時間を
生き延びた分担はこうです。

| 誰 | 何をするか |
|---|---|
| 人間 | 本が何かを決める: 物語のテキスト、ページに必要なポーズ、パレット、レンダーが十分かの判断 |
| エージェント | 測り、1つだけ変え、ゲートを回し、数を報告する。変更を再現可能にするスクリプトを書く |
| ツール | 決定的に描く（Guaardvark）、決定的に出力する（生成器）、差分があれば拒否する（ゲート） |

このリポジトリの失敗から、払った順に出てきた規則です。

1. **引き継ぎ書を信じず、そのゲートを回す。** この作業を始めた引き継ぎ書は「すべて緑」と
   書いていましたが、`overscan_check.py` は4ページで失敗しました。
2. **何かを置く前に測る。** キャプションのスクリムがキャンバス下端 280 px を占めます
   （y=1000 で透明、y≈1078 で不透明）。だから足元は y ≤ 約1030 に置きます。この測定より前の
   配置はすべて推測で、高く見積もったものは宙に浮きます。
3. **変更1つにゲート1回。** レンダーは約85秒、ゲートは約5秒。この比率がループを安全にします。
4. **形容詞ではなく数を報告する。** 「10/10 pages, 47/47 layer images」は結果です。
   「正しく見える」は結果ではなく、ページが描画されることを証明するのはスクリーンショットだけ
   です。
5. **拒否されたときはユーザーの言葉をそのまま引用する。** このランの転換点は一文でした —
   *「p8 のビスケットはベッドに寝ていたのに、今は立っている。ページの記述に従ってほしい」* —
   そしてそれは16個のスチルを変えました。
6. **逃げ道を文書化しておく。** `guaardvark api routes` はエージェントがエンドポイントを
   推測せず発見するためにあり、`git show <commit>:<path>` は上書きしてしまったアートを復元
   するためにあります。
7. **編集ではなく生成器を書く。** 1ページに手で当てた修正は、次の再レンダーのあとでまた手で
   当て直す羽目になります。このリポジトリで長く残った修正はすべてスクリプトです
   （`mud_overlay.py`、`fix_sprite_holes.py`、`sprites_book.py`）。

このリポジトリでエージェントに渡すのに向いたプロンプトの形:

```
Goal: p5's puppy is standing where the caption says it is muddy.
Sources of truth: Scripts/book.fountain (action), Photoshop/biscuit/_sprites/ (stills),
  Photoshop/biscuit/p5/page.layers.yaml (placement).
Do: pick or render the still, set it in the YAML, run Scripts/build_book.sh --check,
  and report the gate output plus a rendered page image.
Don't: edit the generated .lua or assets by hand, re-render a plate without a reason,
  or report success without the gate line.
```
## 7. ここで見た失敗モード（と定着した修正）

| 症状 | 原因 | 修正 |
|---|---|---|
| どのページも同じに見える | 全シーンで設定タグが1つ | ページごとに設定を、ページごとに `plate:` カメラを |
| 2ページが1枚の絵 | レンダーが決定的で `View:` が無い | ページごとに `plate:` を変える |
| 1ページに仔犬が3匹 | キャストがプレートに焼き込まれ、*かつ* スプライトも合成された | キャスト抜きのプレート（`subject_ids: []` + 人物のネガティブ） |
| 空の部屋に少女 | 設定が彼女の名前だった | 場所には場所の名前を付ける |
| 室内の壁の上に空 | 設定に天井の記述が無い | 「…低い梁の天井がフレーム上部を閉じる。空は無い」 |
| 角丸のポストカード枠 | モデルがカードを描いた | `View:` に「ポストカードではない、角丸なし」と書く |
| スチルに二匹目の仔犬、流し、いす、扉 | ポーズ文が場面を名指した | 体だけを説明する |
| 足が浮く／キャプションの下に沈む | 配置が推測 | スチルのキー済み内容 bbox を測り、足元と高さからボックスを解く |
| 選んだスチルが元に戻る | 生成器がスプライトのパスを直書き | ページの `image`/`flip` を生成器に通す |
| bleed 列が「元の列ではない」 | 古いプレートの `bg-large.png` が残っている | 再レンダーのあと大きいソースを再生成する |
| ビデオトラックの `KeyError: 'subject_id'` | 環境には LoRA id が無い | `CAST.get(tag, {}).get("subject_id")` で絞る |
| ビデオでチップが一度も出ないページ | `phaseColours` がビート検出器のパレット外の色 | `phaseColours` にパレット色を使う |
| `--check` の後に `docs/evidence/frame_*.png` が黙って汚れる | ゲートが証明画像を比較せず再生成していた | ゲートから `frame_proof.py --check` を呼ぶ — メモリ上で差分を取り、書き込みません |
| ページと合わなくなったパネル・プレビュー | サムネイルは「見た目だけ」として `--check` で飛ばされていた | 両方のビルドスクリプトで `psd_thumbnails.py --check` — バイト比較で、書き込みません |

## 8. 新しい本のチェックリスト

作業を回す何かのタスクリストにこれをコピーしてください。

```text
[ ] 0. kwik version && kwik doctor; curl /api/health; .venv has yaml+pillow+psd-tools
[ ] 1. kwik new <project> --dir <path>                       (or reuse an existing project)
[ ] 2. decide the book's job; write its source (fountain / sheets.yaml / book.video.yaml / a list of stills)
[ ] 3. author pages:  fountain2pages.py | sprites_book.py | design_build.sh
[ ] 4. render what is missing:  render_pages.py | render_layered.py --poses/--props | upscale_plates.py
[ ] 5. assemble:  create_layered_psd.py <yaml>  →  layers2lua.py <page>  (or build_book.sh)
[ ] 6. gate:      build_book.sh --check · asset_gate.py · overscan_check.py · kwik asset check
[ ] 7. look:      env.book/env.page in main.lua -> kwik run . --skin kwikEditorLandscape; kwik screenshot
[ ] 8. commit per concern: sources / art / tooling / docs — never one blob
```
YAML が表現できないクラス（スプライトシート、sync、animation）を運ぶ必要がある本は、
`biscuit_design` の道を使ってください。`design_build.sh` 型のスクリプト、
`kwik help command <verb>` で完全なパラメータオブジェクト、テーブル値のプロパティはファイル
としてコピー、そしてゲートは `kwik asset check`。

## 9. 5冊を1冊ずつ — プロンプト入力、レンダー出力

パターンは **まず物語、次にそれを読む本** です。以下の各ステップはエージェントに貼れる1つの
プロンプトで、それぞれがゲートの1行と、目で見られる1ページで終わります。この順で作って
ください。`biscuit` がスチル素材ライブラリとページツリーを確立し、以降の本はすべてそこから
導かれます。

ループは5冊とも同じで、§6 が説明しているものです。**ソースを読む → 測る → 1つだけ変える →
ゲートを回す → 数を報告する**。ステップが終わったのは、絵がもっともらしく見えたときではなく、
ゲートが数を出したときです。

### 9.1 `biscuit` — 物語の本（最初にこれを作る）

他のすべては、このステップが生むものを読みます。`Photoshop/biscuit/_sprites/**`（スチル）、
`Photoshop/biscuit/<page>/page.layers.yaml`（ジオメトリ）、そしてプレートとレンダーの
スクリプトです。

```text
Build the story book in biscuit-comes-home.

Sources of truth
  Scripts/book.fountain          the book's text: one scene per page turn, @tags, caption, plate view
  Scripts/fountain2pages.py      the cast + environment descriptions, and the page model
Do
  1. .venv/bin/python Scripts/fountain2pages.py
     then the same with --check until it prints "ok: 10 pages up to date"
  2. render only what is missing:
       render_pages.py <pages> --force        cast-free plates for layered pages
       render_layered.py --poses|--props ...   stills on the flat keyable backdrop
  3. .venv/bin/python Scripts/upscale_plates.py <pages>
     .venv/bin/python Scripts/create_layered_psd.py Photoshop/biscuit/<page>/page.layers.yaml
     .venv/bin/python Scripts/layers2lua.py <pages>
  4. Scripts/build_book.sh --check
Done when
  ok: 10/10 pages, 47/47 layer images match
  ok: 10/10 page(s) — bleed is a crop, no reflection, seams interior-like
  ok: sources and generated files agree
Report
  the three gate lines, plus docs/evidence/final_p5.png
Don't
  edit a generated <page>.lua or assets/images/** by hand
  re-render a plate that is already committed (renders are deterministic; re-rendering is a change)
  place anything without first measuring where the page's ground line is
```
![biscuit、5ページ目](figures/book-biscuit.jpg)

*`biscuit` の p5 — frame proof。プラグイン自身のジオメトリを、インストール済みのレイヤー
PNG に当てたものなので、エンジンが描くページそのものです（960×590 のウィンドウに 480×320）。
ゲート: 10/10 pages、47/47 layer images。*

### 9.2 `biscuit_sprites` — スチル素材のカタログ

読むだけなので安く済みます。2番目に作ってください。ポーズライブラリを1ページずつ確認する
手段になります。

```text
Add a second book, biscuit_sprites, that shows every still the story book can stage.

Sources of truth
  Photoshop/biscuit/_sprites/**            the stills (standing + <character>/<pose>.png)
  Scripts/sprites_book.py                  the page authoring, one page per character
  Scripts/paths.py                         BOOK = os.environ.get("KWIK_BOOK") or "biscuit"
Do
  1. check the layout constants in Scripts/sprites_book.py (grid, panel colour, page list)
  2. Scripts/build_sprites_book.sh
  3. Scripts/build_sprites_book.sh --check
Done when
  ok: 5/5 pages, 109/109 layer images match
  ok: catalogue pages and generated files agree
Report
  the gate lines and the ellie page as it renders
Don't
  hand-write Photoshop/biscuit_sprites/<page>/page.layers.yaml — sprites_book.py owns it
  copy the stills: read them from _sprites/ so the catalogue cannot drift from the book
```
![biscuit_sprites、ellie のページ](figures/book-biscuit_sprites.jpg)

*`biscuit_sprites` — `ellie` のページ。インストール済みのレイヤー PNG から合成したもの
（Simulator が読み込むのと同じピクセル）。5ページ: ellie、biscuit、dad、props、all。*

### 9.3 `biscuit_design` — クラスのベンチ

仕事が違うので道も違います。このページは Kwik の*クラス*（`sprite`、`sync`、`animation`、
`video`、…）を試すもので、YAML では表現できません。だからこの本は **kwik CLI** で作ります。
物語の本のあとに作ってください。キャストのレンダーを共有し、新しいクラスが本番の本に依存
される前に証明される場所だからです。

```text
Add the design book, biscuit_design: one page per Kwik class and per sheet contract.

Sources of truth
  Photoshop/biscuit_design/sheets.yaml       frame size, grid, views per character
  Scripts/design_build.sh                     every layer and command, per page
  docs/DESIGN-BOOK-PAGES.md                   the page spec (§2.5 for the sprite bench)
Do
  1. .venv/bin/python Scripts/design_media.py --make && Scripts/design_sheets.py --pack --install-cast
  2. Scripts/design_build.sh                 (or: Scripts/design_build.sh group text)
  3. .venv/bin/python Scripts/design_media.py --check
     .venv/bin/python Scripts/design_sheets.py --check
     kwik asset check
Done when
  all three gates exit 0 and every page boots with zero Lua errors
Report
  the gate lines, plus one capture per page family
Don't
  call kwik layer add without explicit --x/--y/--size (the layer is tiled into the first free cell)
  call kwik command add with a partial parameter object (the blank is a Lua syntax error at boot)
  pass table props as flags — copy them as files with --layer <f>@<class>
```
![biscuit_design、sprite ベンチ](figures/book-biscuit_design.jpg)

*`biscuit_design` — `sprite` ベンチを Simulator が描いたもの（480×320）。タイトル、凡例、
均等な 4×2 シート、コントロール。このベンチは切り出し済みフレームを画像として描きます。
この本では `display.newSprite` が画面に出ないためです。シート契約はそれでも検証され、印字
されます。ベンチページが描画されることを証明できるのはキャプチャだけです。シート系の3
ページは、メタデータが正しいのに真っ黒で撮れていたことがあります —
`DESIGN-BOOK-PLAN.md` §8b を参照。*

### 9.4 `biscuit-video` — 同じ10ページをクリップに

ビデオの本は、物語の本が落ち着いてから作ってください。クリップは承認済みのページを動かす
ので、ページを再配置するとそれを覆うクリップはすべて無効になります。

```text
Add the video book, biscuit-video: one clip per page turn.

Sources of truth
  Scripts/book.video.yaml                    per story: duration, camera, motion, chroma shots
  Scripts/video_stories.py                   builds pages, requests, and the story record
  docs/VIDEO-PRODUCTION.md                   codecs, chroma route, measured render times
Do
  1. .venv/bin/python Scripts/video_stories.py --check       # prompts + page list up to date
  2. render the takes the plan lists (out/<slug>/clip.mp4), then .venv/bin/python Scripts/to_ogv.py
  3. .venv/bin/python Scripts/video_stories.py               # emit pages, layers, assets
  4. Scripts/build_book.sh --check                            # step 9 re-checks the video track
Done when
  ok: 45 derived video files match the sources   and every page plays in the Simulator
Report
  the gate line and a capture of one page playing
Don't
  claim a clip is finished before out/<slug>/meta.json says completed
  assume a shorter clip is a bug: the model clamps frames, and the story record says so
```
![biscuit-video、再生中](figures/book-biscuit-video.jpg)

*`biscuit-video` — `biscuit-bounds-out` が Simulator で再生されているところ。トランスポート
バーも生きています。クリップは平坦なクロマ場で、実行時にキーされます。だからページには紙と
キャストが見え、緑は見えません。*

### 9.5 `biscuit-video-cropped` — キャラクターごとの変種

比較用の本です。同じストーリーですが、各テイクはキャラクターのボックスに切り出して
エンコードされるので、ページはフルキャンバスの1クリップではなくレイヤーの積み重ねになります。

```text
Add the cropped variant, biscuit-video-cropped: same stories, layers encoded to each character's box.

Sources of truth
  Scripts/video_stories.py · emit_cropped_book() and the cropped_book block in book.video.yaml
  out/<slug>/chroma.json                     the measured crop per take
Do
  1. .venv/bin/python Scripts/video_stories.py
  2. .venv/bin/python Scripts/video_stories.py --check
Done when
  ok: 45 derived video files match the sources, and 9 pages play cropped to their boxes
Report
  the gate line and a capture of a cropped page
Don't
  edit the two video books' pages by hand — video_stories.py writes both from one source
```
![biscuit-video-cropped](figures/book-biscuit-video-cropped.jpg)

*`biscuit-video-cropped` — `biscuit-comes-home` をキャラクターごとのクロップとトランスポート
バー付きで。`biscuit-video` はフルキャンバスのまま残すので、2冊を同じソースで比較できます。*

### 毎回エージェントに渡すもの

推測せずに動くために必要なものは、6つのファイルに入っています。どれも、本来あなたに聞かれる
はずだった質問への答えです。

| ファイル | 答えること |
|---|---|
| `Scripts/book.fountain` | この本が何か、ページごとに |
| `Photoshop/<book>/<page>/page.layers.yaml` | どこに何が座るか（PSD px） |
| `Scripts/paths.py` | そのコマンドがどのブックに触るか（`KWIK_BOOK`） |
| その本のビルドスクリプト | 正確な手順とそのゲート |
| ページの `page.model.md` | そのページがレンダラに実際に送るもの |
| `docs/HANDOFF-BG-STYLE.md` | 自明でない制約（スクリム、決定性、命名） |

エージェントにスクリーンショットと願い事を渡してはいけません。YAML と、ゲートと、そのページが
満たすべき本文の一文を渡してください。

## 10. 詳細はどこにあるか

| トピック | 文書 |
|---|---|
| ページツリー、ジオメトリ契約、ビルドとゲート | [`PIPELINE.md`](PIPELINE.md) |
| アートディレクション、レイヤーページ、スチルとポーズ | [`HANDOFF-BG-STYLE.md`](HANDOFF-BG-STYLE.md) |
| Fountain → ページモデル → YAML | [`PAGE-GENERATION-PLAN.md`](PAGE-GENERATION-PLAN.md)、[`PAGE-GENERATION-PROCESS.md`](PAGE-GENERATION-PROCESS.md) |
| デザイン本の17のベンチページ | [`DESIGN-BOOK-PLAN.md`](DESIGN-BOOK-PLAN.md)、[`DESIGN-BOOK-PAGES.md`](DESIGN-BOOK-PAGES.md) |
| ビデオ: クロマ、コーデック、ストーリーごとの仕様 | [`VIDEO-PRODUCTION.md`](VIDEO-PRODUCTION.md)、[`VIDEO-HANDOFF.md`](VIDEO-HANDOFF.md) |
| kwik CLI の実出力 | [`KWIK-CLI-EXAMPLES.md`](KWIK-CLI-EXAMPLES.md) |
| guaardvark CLI の実出力 | [`GUAARDVARK-CLI-EXAMPLES.md`](GUAARDVARK-CLI-EXAMPLES.md) |
| このランがどう進んだか、証拠付き | `journey-sprite-book.html`（EN）、`journey-sprite-book_jp.html`（JA） |
