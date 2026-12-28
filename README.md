# Awesome Headless Agents [![Awesome](https://awesome.re/badge.svg)](https://awesome.re) [![GitHub stars](https://img.shields.io/github/stars/jackypan1989/awesome-headless-agents?style=social)](https://github.com/jackypan1989/awesome-headless-agents/stargazers)

> A curated list of tools that AI agents can operate **without a GUI** — CLIs, headless browsers, APIs, sandboxes, and MCP servers that work unattended, with no TTY and no human clicking "OK".

Most "awesome agent" lists catalog the agents themselves. This one catalogs what agents **use**: the building blocks that are legible, composable, and reliable when nobody is watching.

Agents can query the same list as JSON in [tools.json](tools.json); see [the example](#this-list--tools-for-a-task).

## Contents

- [Inclusion Criteria](#inclusion-criteria)
- [Toolchains](#toolchains)
- [Search APIs](#search-apis)
- [Web Fetch & Extraction](#web-fetch--extraction)
- [Headless Browsers](#headless-browsers)
- [Browser Automation](#browser-automation)
- [Document Conversion](#document-conversion)
- [Media & Speech](#media--speech)
- [Rendering & Publishing](#rendering--publishing)
- [JSON & Text Processing](#json--text-processing)
- [Data & Query](#data--query)
- [Storage & Transfer](#storage--transfer)
- [Secrets & Auth](#secrets--auth)
- [Sandboxes & Execution](#sandboxes--execution)
- [Developer Workflow](#developer-workflow)
- [Codebase Context](#codebase-context)
- [Code Quality & Security](#code-quality--security)
- [Testing & QA](#testing--qa)
- [Cloud & Infra CLIs](#cloud--infra-clis)
- [Logs & Observability](#logs--observability)
- [Notifications](#notifications)
- [MCP Servers](#mcp-servers)

## Inclusion Criteria

A tool belongs here only if it passes the **headless test**:

| Rule                     | What it means                                                                   |
| ------------------------ | ------------------------------------------------------------------------------- |
| **Runs unattended**      | Works with no TTY, no interactive prompt, no GUI step required.                 |
| **Machine-readable I/O** | Offers JSON, NDJSON, Markdown, or another structured format an agent can parse. |
| **Predictable failure**  | Non-zero exit codes / explicit errors, not silent partial success.              |
| **Scriptable auth**      | Credentials via env vars, files, or tokens; no mandatory browser login loop.    |
| **Maintained**           | Meaningful activity within the last 12 months.                                  |

Excluded: GUI-first apps with a thin CLI wrapper, the agents themselves (see [Related Lists](#related-lists)), and end-user products.

**Legend:** 🆓 open source · 💲 paid / hosted · 🔌 has an MCP server · ★ GitHub/GitLab stars, refreshed weekly

## Toolchains

Headless tools earn their place when they compose: each step reads text, writes structured output to stdout, and fails loudly. Run chains under `set -euo pipefail` so a failure anywhere stops the pipeline instead of handing the next tool empty input.

### This list → tools for a task

**Tools:** curl → jq

```sh
curl -sf https://raw.githubusercontent.com/jackypan1989/awesome-headless-agents/main/tools.json \
  | jq -c '.tools[] | select(.open_source and (.description | test("pdf"; "i")))
           | {name, section, url, description}'
```

Each tool also has `subsection`, `paid`, `has_mcp_server`, and `stars` (rounded, `null` when unknown). Standalone MCP servers are under the `MCP Servers` section.

### Search → read the top results

**Tools:** Tavily → jq → Jina Reader

```sh
curl -sf https://api.tavily.com/search \
  -H "Authorization: Bearer $TAVILY_API_KEY" -H 'Content-Type: application/json' \
  -d '{"query": "headless browser for AI agents", "max_results": 3}' \
  | jq -r '.results[].url' \
  | xargs -I{} curl -sf https://r.jina.ai/{} > sources.md
```

### Web page → Markdown → matches as JSON

**Tools:** Jina Reader → ripgrep → jq

```sh
curl -sf https://r.jina.ai/https://example.com > page.md
rg --json -i 'domain' page.md \
  | jq -c 'select(.type == "match") | {line: .data.line_number, text: .data.lines.text}'
```

### Article → metadata as JSON

**Tools:** Trafilatura → jq

```sh
trafilatura -u https://simonwillison.net/2024/Dec/31/llms-in-2024/ --json --with-metadata \
  | jq '{title, author, date, chars: (.text | length)}'
```

### Any document → searchable Markdown

**Tools:** MarkItDown → ripgrep → jq

```sh
markitdown quarterly-report.pdf -o report.md
rg --json -i 'revenue' report.md | jq -c 'select(.type == "match") | .data.lines.text'
```

### JSON data → PDF report

**Tools:** gh → Typst

```sh
gh api 'repos/astral-sh/uv/releases?per_page=10' \
  --jq '[.[] | {tag: .tag_name, date: .published_at[:10]}]' > releases.json
cat > report.typ <<'EOF'
#let rows = json("releases.json")
= uv releases
#table(columns: 2, [*Tag*], [*Date*], ..rows.map(r => (r.tag, r.date)).flatten())
EOF
typst compile report.typ report.pdf
```

Typst reads the JSON itself, so the agent writes only the layout, not the data.

### Text description → architecture diagram

**Tools:** D2

```sh
d2 - diagram.svg <<'EOF'
agent -> browser: drive
browser -> page: render
page -> agent: markdown
EOF
```

### Legacy CLI output → JSON

**Tools:** jc → jq

```sh
dig example.com | jc --dig | jq -r '.[].answer[].data'
```

### Codebase → TODO inventory

**Tools:** ripgrep → jq

```sh
rg --json 'TODO|FIXME' src \
  | jq -s '[.[] | select(.type == "match") | .data.path.text]
           | group_by(.) | map({file: .[0], count: length}) | sort_by(-.count)'
```

### Remote repository → one context file

**Tools:** Repomix

```sh
npx repomix --remote jqlang/jq --include 'src/**/*.c,src/**/*.h' \
  --compress --style markdown -o jq-context.md
```

Packs the matching files and a directory tree into one Markdown file an agent can read; `--compress` keeps signatures and drops function bodies.

### Lint findings → counts per rule

**Tools:** Ruff → jq

```sh
ruff check --exit-zero --output-format json . \
  | jq 'group_by(.code) | map({code: .[0].code, count: length}) | sort_by(-.count)'
```

`--exit-zero` keeps findings from stopping the pipeline; drop it to fail on any finding.

### Dependencies → high-severity CVEs

**Tools:** Trivy → jq

```sh
trivy fs --quiet --format json --scanners vuln . \
  | jq '[.Results[]?.Vulnerabilities[]? | select(.Severity == "HIGH" or .Severity == "CRITICAL")
         | {pkg: .PkgName, id: .VulnerabilityID, fixed: .FixedVersion}]'
```

### Git history → leaked secrets

**Tools:** Gitleaks → jq

```sh
gitleaks git . --redact --exit-code 0 --no-banner --report-format json --report-path - \
  | jq '[.[] | {file: .File, line: .StartLine, rule: .RuleID, commit: .Commit[:7]}]'
```

`--redact` keeps the secrets themselves out of the report, so the output is safe to pass to a model.

### GitHub activity → SQL

**Tools:** gh → DuckDB

```sh
gh pr list --repo cli/cli --state merged --limit 100 --json number,author,mergedAt > prs.json
duckdb -json -c "SELECT author.login AS author, count(*) AS prs FROM 'prs.json' GROUP BY 1 ORDER BY 2 DESC LIMIT 5"
```

### Remote Parquet → SQL, no download

**Tools:** DuckDB

```sh
duckdb -json -c "SELECT l_returnflag, count(*) AS n
  FROM 'https://shell.duckdb.org/data/tpch/0_01/parquet/lineitem.parquet' GROUP BY 1"
```

DuckDB reads Parquet, CSV, and JSON over HTTP(S) and S3 directly, fetching only the columns the query needs.

### API responses → a local SQLite table

**Tools:** gh → sqlite-utils

```sh
gh api 'repos/astral-sh/uv/releases?per_page=100' \
  | sqlite-utils insert releases.db releases - --pk id --alter --replace
sqlite-utils releases.db "SELECT tag_name, published_at FROM releases ORDER BY published_at DESC LIMIT 5"
```

`--replace` makes reruns safe, and later queries need no network.

### Failed CI run → error lines

**Tools:** gh → ripgrep

```sh
run=$(gh run list --status failure --limit 1 --json databaseId --jq '.[0].databaseId')
gh run view "$run" --log-failed | rg '##\[error\]|Error:'
```

### Web page → CI gate on Lighthouse scores

**Tools:** Lighthouse → jq

```sh
lighthouse https://example.com --output=json --quiet --only-categories=performance,accessibility \
  --chrome-flags="--headless=new" \
  | jq -e '.categories | map_values(.score) | (.performance >= 0.9 and .accessibility >= 0.9)'
```

`jq -e` exits non-zero when the expression is false, so a score drop fails the job.

### Markdown links → broken URLs

**Tools:** lychee → jq

```sh
lychee --format json --no-progress README.md > links.json || [ $? -eq 2 ]
jq -c '.error_map[][] | {url, status: .status.text}' links.json
```

lychee exits 2 when it finds broken links; `|| [ $? -eq 2 ]` lets the script read the report while any other failure still stops it.

### Markdown links → repository health

**Tools:** ripgrep → gh → jq

```sh
rg -o 'github\.com/[^/)]+/[^/)#]+' README.md | sort -u | cut -d/ -f2- \
  | while read -r repo; do
      gh api "repos/$repo" \
        | jq -c --arg want "$repo" '{want: $want, now: .full_name, archived, pushed_at}
                                    | select(.archived or .now != .want)'
    done
```

Prints only repositories that were archived or renamed, the check this list runs on itself.

### Project tasks → JSON

**Tools:** just → jq

```sh
just --dump --dump-format json | jq -r '.recipes | to_entries[] | "\(.key)\t\(.value.doc // "")"'
```

An agent can discover what a project lets it run, with each recipe's doc comment, before running anything.

### Agent-generated code → restricted execution

**Tools:** sandbox-runtime

```sh
srt --settings srt-settings.json python3 generated.py
```

Filesystem and network access outside the allowlist in `srt-settings.json` is blocked at the OS level, so a misbehaving script fails instead of reaching your files or the internet.

## Search APIs

_Find sources. Hosted APIs that return ranked results as JSON._

- [Brave Search API](https://brave.com/search/api/) 💲 🔌 - Independent web index via API.
- [Exa](https://exa.ai) 💲 🔌 - Neural search API with content retrieval.
- [Linkup](https://www.linkup.so) 💲 🔌 - Web search API that returns ranked results, a sourced answer, or JSON matching a schema you supply.
- [Perplexity Search API](https://docs.perplexity.ai/docs/search/quickstart) 💲 🔌 - Ranked web results with titles, URLs, snippets, and dates from one POST request.
- [SearXNG](https://github.com/searxng/searxng) 🆓 ★ 40.9k - Self-hosted metasearch engine; its search API returns JSON with `format=json` once enabled.
- [SerpApi](https://serpapi.com) 💲 🔌 - Returns results from Google, Bing, YouTube, and other search engines as structured JSON.
- [Tavily](https://tavily.com) 💲 🔌 - Search API designed for agents and RAG.

## Web Fetch & Extraction

_Turn a URL into clean Markdown or structured data without driving a browser._

- [Crawl4AI](https://github.com/unclecode/crawl4ai) 🆓 ★ 89.5k - LLM-friendly crawler that outputs clean Markdown.
- [Crawlee](https://github.com/apify/crawlee) 🆓 ★ 26.9k - Crawling and scraping library for Node.js and Python that stores results as JSON datasets.
- [curl](https://github.com/curl/curl) 🆓 ★ 43.9k - Transfers data over HTTP and dozens of other protocols; `--fail` exits non-zero on HTTP errors and `-w '%{json}'` reports transfer details.
- [Firecrawl](https://github.com/firecrawl/firecrawl) 🆓 💲 🔌 ★ 225k - Turns websites into LLM-ready Markdown or structured data.
- [httpx](https://github.com/projectdiscovery/httpx) 🆓 ★ 10.8k - HTTP toolkit that probes URLs at scale; `-json` writes JSON Lines.
- [Jina Reader](https://github.com/jina-ai/reader) 🆓 💲 ★ 12.4k - Prefix any URL to get LLM-friendly content.
- [Katana](https://github.com/projectdiscovery/katana) 🆓 ★ 18.1k - Fast crawling and spidering framework with JSON output.
- [monolith](https://github.com/Y2Z/monolith) 🆓 ★ 15.7k - Saves a complete web page, with CSS, images, and scripts embedded, as a single HTML file.
- [Scrapy](https://github.com/scrapy/scrapy) 🆓 ★ 66k - Python crawling framework; `scrapy crawl <spider> -O items.json` writes scraped items as JSON.
- [Trafilatura](https://github.com/adbar/trafilatura) 🆓 ★ 7.4k - Main-text extraction from web pages; CLI and Python.
- [xh](https://github.com/ducaale/xh) 🆓 ★ 8.3k - Friendly HTTP client; scriptable alternative to curl.

## Headless Browsers

_Browser engines that run with no display._

- [Chrome Headless Shell](https://developer.chrome.com/docs/automation-and-testing/headless-chrome-shell) 🆓 - The standalone headless build of Chromium.
- [Lightpanda](https://github.com/lightpanda-io/browser) 🆓 ★ 43.9k - Headless browser written from scratch in Zig for AI and automation; CDP-compatible with a fraction of Chrome's memory.
- [Moli](https://github.com/lexmount/moli) 🆓 ★ 25.6k - Headless browser for AI agents written in Rust; one endpoint serves CDP, WebDriver Classic, and WebDriver BiDi.

## Browser Automation

_Drive a browser when fetching isn't enough: logins, JavaScript-heavy pages, multi-step flows._

- [agent-browser](https://github.com/vercel-labs/agent-browser) 🆓 ★ 56.9k - Browser automation CLI built for AI agents.
- [Browser Use](https://github.com/browser-use/browser-use) 🆓 ★ 125k - Makes websites accessible to AI agents.
- [Browserbase](https://www.browserbase.com) 💲 - Hosted headless browser infrastructure.
- [chromedp](https://github.com/chromedp/chromedp) 🆓 ★ 13.4k - Go library that drives Chrome over the DevTools Protocol, headless by default.
- [Playwright](https://github.com/microsoft/playwright) 🆓 🔌 ★ 104k - Cross-browser automation; the de facto foundation for most agent browser layers.
- [Playwright CLI](https://github.com/microsoft/playwright-cli) 🆓 ★ 16.2k - Token-efficient Playwright commands for coding agents, with navigation, snapshots, and screenshots plus installable skills.
- [Puppeteer](https://github.com/puppeteer/puppeteer) 🆓 ★ 96k - JavaScript API for headless Chrome and Firefox.
- [Rod](https://github.com/go-rod/rod) 🆓 ★ 7.2k - Go driver for the Chrome DevTools Protocol with automatic waits and a headless default.
- [Selenium](https://github.com/SeleniumHQ/selenium) 🆓 ★ 34.7k - WebDriver automation for every major browser, with bindings in many languages and Selenium Grid for remote runs.
- [shot-scraper](https://github.com/simonw/shot-scraper) 🆓 ★ 2.6k - Takes screenshots from one command or a YAML file; `shot-scraper javascript` runs JS in a page and prints the result as JSON.
- [Skyvern](https://github.com/Skyvern-AI/skyvern) 🆓 💲 🔌 ★ 23.8k - Automates browser workflows with LLMs and computer vision through an API.
- [Stagehand](https://github.com/browserbase/stagehand) 🆓 ★ 26.4k - SDK for browser agents on top of Playwright.
- [Steel](https://github.com/steel-dev/steel-browser) 🆓 ★ 8.2k - Open-source browser API for agents with session management.

## Document Conversion

_Turn PDFs, Office files, and other formats into text an LLM can read._

- [Apache Tika](https://github.com/apache/tika) 🆓 ★ 4.2k - Detects and extracts text and metadata from over a thousand file types; `tika-app --json` prints metadata as JSON.
- [Docling](https://github.com/docling-project/docling) 🆓 ★ 72.5k - Document parsing with layout and table understanding.
- [Marker](https://github.com/datalab-to/marker) 🆓 ★ 41.4k - Converts PDFs and documents to Markdown, HTML, or JSON via `--output_format`.
- [MarkItDown](https://github.com/microsoft/markitdown) 🆓 🔌 ★ 205k - Converts Office files, PDFs, and more to Markdown for LLMs.
- [MinerU](https://github.com/opendatalab/MinerU) 🆓 ★ 87.4k - Parses PDFs into LLM-ready Markdown; `mineru parse --json` for structured output.
- [OCRmyPDF](https://github.com/ocrmypdf/OCRmyPDF) 🆓 ★ 35.6k - Adds a searchable OCR text layer to scanned PDFs; `--sidecar` writes the recognized text to a file.
- [olmOCR](https://github.com/allenai/olmocr) 🆓 ★ 19.9k - Converts PDFs and images to clean Markdown with a vision language model, keeping reading order, tables, and equations.
- [Pandoc](https://github.com/jgm/pandoc) 🆓 ★ 47.4k - Universal document converter.
- [pdfplumber](https://github.com/jsvine/pdfplumber) 🆓 ★ 11k - Extracts text, tables, and character positions from PDFs; the CLI emits JSON or CSV.
- [Tesseract](https://github.com/tesseract-ocr/tesseract) 🆓 ★ 78.1k - OCR engine for 100+ languages; `tsv` and hOCR output include word positions and confidence.
- [Unstructured](https://github.com/Unstructured-IO/unstructured) 🆓 💲 ★ 16k - Partitions PDFs, HTML, Office files, and emails into typed JSON elements for LLM pipelines.

## Media & Speech

_Download, inspect, and transcribe audio and video._

- [ExifTool](https://github.com/exiftool/exiftool) 🆓 ★ 5.5k - Reads and writes metadata in images, audio, video, and PDFs; `-json` prints it as JSON.
- [faster-whisper](https://github.com/SYSTRAN/faster-whisper) 🆓 ★ 27.9k - Whisper on CTranslate2, several times faster on CPU and GPU, with word-level timestamps.
- [FFmpeg](https://github.com/FFmpeg/FFmpeg) 🆓 ★ 70.8k - Converts and processes audio and video; `ffprobe -of json` reports stream metadata.
- [ImageMagick](https://github.com/ImageMagick/ImageMagick) 🆓 ★ 18.2k - Converts, resizes, and composites images in 200+ formats; `magick identify` and the `json:` format report image details.
- [Piper](https://github.com/OHF-Voice/piper1-gpl) 🆓 ★ 6.8k - Fast local neural text-to-speech that turns text arguments or stdin into WAV files.
- [whisper.cpp](https://github.com/ggml-org/whisper.cpp) 🆓 ★ 56.5k - Local speech-to-text in C/C++; `--output-json` writes timestamped transcripts.
- [yt-dlp](https://github.com/yt-dlp/yt-dlp) 🆓 ★ 219k - Downloads audio and video from thousands of sites; `-J` dumps metadata as JSON.

## Rendering & Publishing

_Turn text an agent writes into PDFs, diagrams, slides, and recordings._

- [D2](https://github.com/d2lang/d2) 🆓 ★ 26.3k - Declarative diagram language with automatic layout; renders SVG, PNG, or PDF and reads from stdin.
- [Gotenberg](https://github.com/gotenberg/gotenberg) 🆓 ★ 13.9k - Docker-based API that converts HTML, Markdown, and Office files to PDF with Chromium and LibreOffice.
- [LibreOffice](https://github.com/LibreOffice/core) 🆓 ★ 4.9k - Office suite whose `soffice --headless --convert-to` turns DOCX, XLSX, and PPTX into PDF and other formats.
- [Marp CLI](https://github.com/marp-team/marp-cli) 🆓 ★ 4k - Converts Markdown into slide decks as HTML, PDF, or PPTX.
- [Mermaid CLI](https://github.com/mermaid-js/mermaid-cli) 🆓 ★ 5.2k - Renders Mermaid diagrams from `.mmd` or Markdown files to SVG, PNG, or PDF in headless Chromium.
- [Quarto](https://github.com/quarto-dev/quarto-cli) 🆓 ★ 6.3k - Renders Markdown with executable Python, R, or Julia into HTML, PDF, Word, and slide reports.
- [Typst](https://github.com/typst/typst) 🆓 ★ 58.1k - Markup-based typesetting that compiles to PDF in milliseconds and reads JSON, CSV, and YAML data directly.
- [VHS](https://github.com/charmbracelet/vhs) 🆓 ★ 21.7k - Records terminal sessions from a script file to GIF, MP4, or WebM.
- [WeasyPrint](https://github.com/Kozea/WeasyPrint) 🆓 ★ 9.9k - Converts HTML and CSS to PDF without a browser, including paged-media CSS.

## JSON & Text Processing

_Filter, reshape, and search tool output inside a pipeline._

- [ast-grep](https://github.com/ast-grep/ast-grep) 🆓 ★ 17.2k - Structural code search and rewrite over syntax trees, with `--json` output.
- [dasel](https://github.com/TomWright/dasel) 🆓 ★ 8.2k - One selector syntax to query and modify JSON, YAML, TOML, XML, CSV, and more.
- [fd](https://github.com/sharkdp/fd) 🆓 ★ 45.6k - Fast `find` alternative that respects `.gitignore`; `-0` and `--exec` pipe results safely.
- [htmlq](https://github.com/mgdm/htmlq) 🆓 ★ 7.6k - Like jq for HTML: extracts elements, text, or attributes with CSS selectors.
- [jc](https://github.com/kellyjonbrazil/jc) 🆓 ★ 8.7k - Converts legacy CLI output into JSON.
- [jq](https://github.com/jqlang/jq) 🆓 ★ 36.6k - Command-line JSON processor.
- [Miller](https://github.com/johnkerl/miller) 🆓 ★ 10.1k - Like awk/sed for CSV, TSV, and JSON.
- [ripgrep](https://github.com/BurntSushi/ripgrep) 🆓 ★ 71.3k - Fast recursive search with `--json` output.
- [sd](https://github.com/chmln/sd) 🆓 ★ 7.5k - Find and replace with familiar regex syntax, as a predictable `sed` alternative for scripted edits.
- [yq](https://github.com/mikefarah/yq) 🆓 ★ 16.5k - Like jq, but for YAML, XML, and TOML.

## Data & Query

_Run SQL over files and API results without a database server._

- [ClickHouse](https://github.com/ClickHouse/ClickHouse) 🆓 💲 ★ 51.8k - Columnar analytics database; `clickhouse local` runs SQL over local or remote files with no server.
- [Datasette](https://github.com/simonw/datasette) 🆓 ★ 11.9k - Serves SQLite databases with a JSON API for every table and query.
- [Dolt](https://github.com/dolthub/dolt) 🆓 ★ 25.2k - SQL database with Git-style branches, diffs, and merges; `dolt sql -r json` returns results as JSON.
- [DuckDB](https://github.com/duckdb/duckdb) 🆓 ★ 44.5k - In-process SQL over CSV, Parquet, and JSON; `-json` output mode.
- [SQLite](https://sqlite.org) 🆓 - Embedded SQL database; `sqlite3 -json` returns structured query results.
- [sqlite-utils](https://github.com/simonw/sqlite-utils) 🆓 ★ 2.3k - Loads JSON and CSV into SQLite and runs queries that return JSON by default.
- [Steampipe](https://github.com/turbot/steampipe) 🆓 ★ 8.1k - Queries cloud and SaaS APIs with SQL; `--output json` for results.
- [usql](https://github.com/xo/usql) 🆓 ★ 10.2k - One CLI for PostgreSQL, MySQL, SQLite, SQL Server, and many other databases, with JSON and CSV output.

## Storage & Transfer

_Move, back up, and version files across local disks and cloud storage._

- [DVC](https://github.com/treeverse/dvc) 🆓 ★ 16.1k - Versions large files and datasets alongside Git and syncs them with S3, Azure, Google Cloud, or SSH; `dvc data status --json` reports changes.
- [Git LFS](https://github.com/git-lfs/git-lfs) 🆓 ★ 14.7k - Keeps large files outside Git history and fetches them on demand; `git lfs ls-files --json` lists what is tracked and downloaded.
- [Kopia](https://github.com/kopia/kopia) 🆓 ★ 15.2k - Encrypted, deduplicated snapshots to local or cloud storage; `--json` on list commands.
- [rclone](https://github.com/rclone/rclone) 🆓 ★ 62k - Syncs files with dozens of cloud storage providers; `rclone lsjson` lists objects as JSON.
- [restic](https://github.com/restic/restic) 🆓 ★ 38.3k - Encrypted, deduplicated backups to local or cloud storage, with `--json` output.

## Secrets & Auth

_Hand credentials to agents without a browser login._

- [age](https://github.com/FiloSottile/age) 🆓 ★ 25.1k - Simple file encryption with small explicit keys, designed for scripting.
- [Bitwarden CLI](https://github.com/bitwarden/clients) 🆓 💲 ★ 14.5k - Password manager CLI (`bw`) with JSON output and a `BW_SESSION` token for unattended use.
- [Doppler CLI](https://github.com/DopplerHQ/cli) 🆓 💲 ★ 413 - Secrets manager CLI; `doppler run -- <cmd>` injects secrets as env vars, authenticated by a service token.
- [dotenvx](https://github.com/dotenvx/dotenvx) 🆓 ★ 5.9k - Encrypted `.env` files; `dotenvx run -- <cmd>` decrypts and injects values with a private key from the environment.
- [Infisical](https://github.com/Infisical/infisical) 🆓 💲 ★ 34.5k - Secrets manager; `infisical export --format=json` or `infisical run` injects secrets into a process.
- [OpenBao](https://github.com/openbao/openbao) 🆓 ★ 9.9k - Open-source fork of HashiCorp Vault for secrets management, with `-format=json` output.
- [SOPS](https://github.com/getsops/sops) 🆓 ★ 24.2k - Encrypts values inside YAML, JSON, and ENV files; `sops -d` decrypts in scripts.

## Sandboxes & Execution

_Run agent-generated code where it can't damage the host._

- [Agent Sandbox](https://github.com/kubernetes-sigs/agent-sandbox) 🆓 ★ 5k - Kubernetes controller for isolated, stateful sandbox pods for agent runtimes, with gVisor or Kata isolation.
- [AIO Sandbox](https://github.com/agent-infra/sandbox) 🆓 🔌 ★ 6.5k - Browser, shell, file system, VS Code Server, and MCP in a single Docker container.
- [Cloudflare Sandbox SDK](https://github.com/cloudflare/sandbox-sdk) 💲 ★ 1.2k - Isolated containers on Cloudflare's network, controlled from Workers.
- [E2B](https://github.com/e2b-dev/E2B) 🆓 💲 ★ 15.4k - Secure cloud sandboxes for running AI-generated code.
- [Judge0](https://github.com/judge0/judge0) 🆓 💲 ★ 4.5k - Self-hostable code execution API for 60+ languages with JSON requests and results.
- [microsandbox](https://github.com/superradcompany/microsandbox) 🆓 ★ 9.6k - Local-first microVM runtime for running untrusted code.
- [Modal](https://github.com/modal-labs/modal-client) 💲 ★ 546 - Programmatic containers with optional GPUs via Modal Sandboxes.
- [OpenSandbox](https://github.com/opensandbox-group/OpenSandbox) 🆓 ★ 18.7k - Self-hosted sandbox runtime for AI agents.
- [Pyodide](https://github.com/pyodide/pyodide) 🆓 ★ 15k - CPython in WebAssembly, for running Python inside Node.js or a browser without host access.
- [sandbox-runtime](https://github.com/anthropics/sandbox-runtime) 🆓 ★ 8.6k - OS-level filesystem and network restrictions for any process, no container required.
- [Vercel Sandbox](https://github.com/vercel/sandbox) 💲 ★ 250 - Ephemeral Firecracker microVMs for untrusted code, with SDK and CLI.

### Isolation Primitives

_Lower-level isolation that sandboxes like the ones above are built on._

- [bubblewrap](https://github.com/containers/bubblewrap) 🆓 ★ 10.1k - Unprivileged Linux sandboxing tool used by Flatpak.
- [Deno](https://github.com/denoland/deno) 🆓 ★ 109k - JavaScript and TypeScript runtime that denies file, network, and env access unless granted with `--allow-*` flags.
- [Firecracker](https://github.com/firecracker-microvm/firecracker) 🆓 ★ 38.8k - Lightweight microVM monitor behind AWS Lambda and several agent sandboxes.
- [gVisor](https://github.com/gvisor/gvisor) 🆓 ★ 20.4k - User-space application kernel that isolates containers from the host.
- [Kata Containers](https://github.com/kata-containers/kata-containers) 🆓 ★ 9.4k - OCI containers that each run in a lightweight VM with its own kernel.
- [nsjail](https://github.com/google/nsjail) 🆓 ★ 4.3k - Process isolation with Linux namespaces, cgroups, rlimits, and seccomp-bpf filters.
- [Podman](https://github.com/podman-container-tools/podman) 🆓 ★ 33.6k - Daemonless, rootless OCI containers; `--format json` on inspect and list commands.
- [Wasmtime](https://github.com/bytecodealliance/wasmtime) 🆓 ★ 19.1k - WebAssembly runtime whose WASI modules only see the directories and sockets you grant.

## Developer Workflow

_Operate repositories, CI, and project tasks from the command line._

- [act](https://github.com/nektos/act) 🆓 ★ 73k - Runs GitHub Actions workflows locally in containers, with `--json` log output.
- [Dagger](https://github.com/dagger/dagger) 🆓 💲 ★ 16.9k - Runs build and test pipelines as code in containers, the same way locally and in CI.
- [gh](https://github.com/cli/cli) 🆓 🔌 ★ 47.9k - GitHub CLI with `--json` and `--jq` on most commands.
- [glab](https://gitlab.com/gitlab-org/cli) 🆓 ★ 1.2k - GitLab CLI with JSON output.
- [hyperfine](https://github.com/sharkdp/hyperfine) 🆓 ★ 29.6k - Command-line benchmarking with warmups and statistics; `--export-json` saves results.
- [just](https://github.com/casey/just) 🆓 ★ 37.2k - Command runner; `just --list` lets agents discover project tasks.
- [mise](https://github.com/jdx/mise) 🆓 ★ 37.5k - Pins tool versions, env vars, and tasks per project; `mise ls --json` lists installed tools.
- [pre-commit](https://github.com/pre-commit/pre-commit) 🆓 ★ 15.7k - Runs a repo's configured hooks; `pre-commit run --all-files` checks everything in one command.
- [Task](https://github.com/go-task/task) 🆓 ★ 16.5k - YAML-based task runner; `task --list --json` lets agents discover tasks.
- [uv](https://github.com/astral-sh/uv) 🆓 ★ 94k - Fast Python package manager; `uvx` runs any Python CLI in a throwaway environment.

## Codebase Context

_Pack, index, and measure a codebase so an agent can load what it needs._

- [gitingest](https://github.com/coderamp-labs/gitingest) 🆓 ★ 16.4k - Turns a local path or GitHub URL into a prompt-friendly text digest of the repository.
- [Repomix](https://github.com/yamadashy/repomix) 🆓 🔌 ★ 30.2k - Packs a repository into one XML, Markdown, or plain-text file, with token counts and optional compression.
- [scc](https://github.com/boyter/scc) 🆓 ★ 9k - Counts lines, code, and complexity per language; `--format json` for machine output.
- [tree-sitter](https://github.com/tree-sitter/tree-sitter) 🆓 ★ 27.9k - Incremental parser; the CLI parses files and runs structural queries across many languages.
- [Universal Ctags](https://github.com/universal-ctags/ctags) 🆓 ★ 7.3k - Indexes symbol definitions; `--output-format=json` emits one JSON object per tag.

## Code Quality & Security

_Linters and scanners that report findings as JSON with non-zero exits._

- [actionlint](https://github.com/rhysd/actionlint) 🆓 ★ 4.5k - Checks GitHub Actions workflow files; `-format '{{json .}}'` prints findings as JSON.
- [Gitleaks](https://github.com/gitleaks/gitleaks) 🆓 ★ 32.2k - Finds hard-coded secrets in Git history and files; `--report-format json`.
- [Ruff](https://github.com/astral-sh/ruff) 🆓 ★ 52.3k - Fast Python linter and formatter; `--output-format json` and `--fix`.
- [Semgrep](https://github.com/semgrep/semgrep) 🆓 💲 ★ 18.6k - Pattern-based static analysis for many languages; `--json` output.
- [ShellCheck](https://github.com/koalaman/shellcheck) 🆓 ★ 40.6k - Static analysis for shell scripts; `-f json1` for machine output.
- [Trivy](https://github.com/aquasecurity/trivy) 🆓 ★ 41.4k - Scans images, filesystems, repos, and IaC for vulnerabilities, misconfigurations, and secrets; `-f json`.

## Testing & QA

_Test APIs, performance, accessibility, and links from the command line._

- [Hurl](https://github.com/Orange-OpenSource/hurl) 🆓 ★ 19.5k - Runs and asserts HTTP requests from plain-text files; `--test` and `--json` for CI.
- [k6](https://github.com/grafana/k6) 🆓 💲 ★ 32.6k - Load testing scripted in JavaScript; thresholds fail the run and `--summary-export` writes JSON.
- [Lighthouse](https://github.com/GoogleChrome/lighthouse) 🆓 ★ 31.4k - Audits performance, accessibility, and SEO in headless Chrome; `--output=json`.
- [lychee](https://github.com/lycheeverse/lychee) 🆓 ★ 4.2k - Fast link checker for Markdown, HTML, and websites; `--format json`.
- [Pa11y](https://github.com/pa11y/pa11y) 🆓 ★ 4.6k - Accessibility tests in headless Chrome; `--reporter json` and non-zero exit on issues.
- [Prism](https://github.com/stoplightio/prism) 🆓 ★ 5.1k - Mock server and request validator generated from an OpenAPI document.
- [WireMock](https://github.com/wiremock/wiremock) 🆓 💲 ★ 7.5k - HTTP mock server driven by JSON stub mappings and an admin API, for testing against fake services.

## Cloud & Infra CLIs

_Provision and inspect infrastructure with machine-readable plans and state._

- [AWS CLI](https://github.com/aws/aws-cli) 🆓 ★ 17.4k - Command-line interface for AWS; `--output json` and `--query` on every command.
- [Azure CLI](https://github.com/Azure/azure-cli) 🆓 ★ 4.7k - Command-line interface for Azure; `--output json` and JMESPath `--query` on every command.
- [doctl](https://github.com/digitalocean/doctl) 🆓 ★ 3.5k - DigitalOcean CLI; `-o json` on every command and an access token from the environment.
- [flyctl](https://github.com/superfly/flyctl) 🆓 ★ 1.7k - Deploys and manages Fly.io apps; `--json` output and `FLY_API_TOKEN` auth.
- [Helm](https://github.com/helm/helm) 🆓 ★ 30.8k - Kubernetes package manager; `helm list -o json` and `helm template` render manifests without a cluster.
- [kubectl](https://github.com/kubernetes/kubectl) 🆓 ★ 3.4k - Kubernetes CLI; `-o json` returns full resource objects.
- [OpenTofu](https://github.com/opentofu/opentofu) 🆓 ★ 31.4k - Open-source Terraform fork; `tofu plan -json` and `tofu show -json` for machine-readable plans.
- [Pulumi](https://github.com/pulumi/pulumi) 🆓 💲 ★ 26.1k - Infrastructure as code in general-purpose languages; `pulumi preview --json` shows planned changes.
- [Wrangler](https://github.com/cloudflare/workers-sdk) 🆓 ★ 4.9k - Cloudflare Workers CLI for deploys, D1, KV, and R2, authenticated by `CLOUDFLARE_API_TOKEN`.

## Logs & Observability

_Query logs and metrics, and emit telemetry, from scripts._

- [lnav](https://github.com/tstack/lnav) 🆓 ★ 10.9k - Log file navigator with a SQL interface; `-n` runs headless and `-c ';SELECT ...'` queries logs from a script.
- [logcli](https://github.com/grafana/loki) 🆓 💲 ★ 29.7k - Loki's CLI for LogQL queries; `--output=jsonl` prints one JSON log line per entry.
- [otel-cli](https://github.com/equinix-labs/otel-cli) 🆓 ★ 727 - Sends OpenTelemetry spans from shell scripts; `otel-cli exec` traces a command.
- [Prometheus](https://github.com/prometheus/prometheus) 🆓 ★ 68.5k - Metrics database whose HTTP API returns JSON; `promtool` checks rules and runs queries from the CLI.
- [stern](https://github.com/stern/stern) 🆓 ★ 4.9k - Tails logs from many Kubernetes pods at once; `--output json` for machine output.
- [Vector](https://github.com/vectordotdev/vector) 🆓 ★ 23.2k - Collects, transforms, and routes logs and metrics with pipelines configured in YAML or TOML.

## Notifications

_Report results back to humans when the job is done._

- [Apprise](https://github.com/caronc/apprise) 🆓 ★ 18.3k - One CLI and API for notifications to Slack, Discord, email, SMS, and many more services.
- [Gotify](https://github.com/gotify/server) 🆓 ★ 16.6k - Self-hosted push notification server; send with an HTTP POST and an app token, and get JSON responses and errors.
- [Himalaya](https://github.com/pimalaya/himalaya) 🆓 ★ 7.9k - Reads, searches, and sends email over IMAP and SMTP, with JSON output for scripts.
- [ntfy](https://github.com/binwiederhier/ntfy) 🆓 💲 ★ 36.4k - Push notifications to phone or desktop with a plain HTTP POST; self-hostable.
- [Resend CLI](https://github.com/resend/resend-cli) 🆓 💲 🔌 ★ 421 - Sends and manages email through Resend; prints JSON when piped and authenticates with `RESEND_API_KEY`.
- [Twilio CLI](https://github.com/twilio/twilio-cli) 🆓 💲 ★ 195 - Sends SMS and calls other Twilio APIs; `-o json` output and API key auth from environment variables.

## MCP Servers

_Standalone servers that expose a tool over the Model Context Protocol. Tools that ship their own MCP server are also tagged 🔌 above._

- [AWS MCP Servers](https://github.com/awslabs/mcp) 🆓 ★ 10.1k - Official MCP servers for AWS documentation, APIs, and individual services.
- [Chrome DevTools MCP](https://github.com/ChromeDevTools/chrome-devtools-mcp) 🆓 ★ 64.9k - Chrome DevTools for agents: debugging, performance traces, and automation, with a `--headless` option.
- [Cloudflare MCP Servers](https://github.com/cloudflare/mcp-server-cloudflare) 🆓 ★ 4.6k - Official MCP servers for Workers, DNS, observability, and other Cloudflare products.
- [Context7](https://github.com/upstash/context7) 🆓 💲 ★ 67k - Up-to-date, version-specific library documentation for LLMs.
- [GitHub MCP Server](https://github.com/github/github-mcp-server) 🆓 ★ 35.6k - Official GitHub MCP server.
- [Grafana MCP](https://github.com/grafana/mcp-grafana) 🆓 ★ 3.8k - Queries Grafana dashboards, Prometheus, Loki, alerts, and incidents.
- [MCP Inspector](https://github.com/modelcontextprotocol/inspector) 🆓 ★ 11.6k - Tests MCP servers; `--cli` mode lists and calls tools from scripts.
- [MCP Reference Servers](https://github.com/modelcontextprotocol/servers) 🆓 ★ 93.3k - Official reference servers for filesystem, Git, fetch, memory, and more.
- [mcporter](https://github.com/openclaw/mcporter) 🆓 ★ 5.2k - Calls MCP servers from the command line or TypeScript, and packages a server as a standalone CLI.
- [Playwright MCP](https://github.com/microsoft/playwright-mcp) 🆓 ★ 41.6k - Browser automation via accessibility snapshots.
- [Serena](https://github.com/oraios/serena) 🆓 ★ 32.6k - Semantic code search and symbol-level editing backed by language servers.
- [Supabase MCP](https://github.com/supabase/mcp) 🆓 ★ 3.1k - Manages Supabase projects, runs SQL, and reads logs through MCP.

## Related Lists

- [awesome-agent-native-services](https://github.com/haoruilee/awesome-agent-native-services) ★ 540 - Services designed for agents from the ground up.
- [awesome-ai-agents](https://github.com/e2b-dev/awesome-ai-agents) ★ 31.5k - Directory of AI agents.
- [awesome-cli-coding-agents](https://github.com/bradAGI/awesome-cli-coding-agents) ★ 1.6k - Terminal-native coding agents.

## Contributing

Contributions welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md) first; every entry must pass the headless test above.

## Footnotes

This list is released under CC0 1.0. See [LICENSE](LICENSE).

[![CC0](https://licensebuttons.net/p/zero/1.0/88x31.png)](https://creativecommons.org/publicdomain/zero/1.0/)
