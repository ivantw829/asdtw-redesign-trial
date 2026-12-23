# 產生器原始檔

三個設計試作的產生器、樣板與檢測工具，2026 年 12 月 23 日從 asdtw-org 的 `style/redesign-trial` 分支移來，那個分支已經刪除。網頁都由這裡的程式產生，要改就改這裡。

## 準備

產生器會讀取 asdtw-org 的頁面與資料，所以要放回 asdtw-org 裡才能執行。試作用的是提交 `70db569` 的內容，換成別的版本，產生的內容會不同。在這個儲藏庫的資料夾依序執行：

```bash
git clone https://github.com/ivantw829/asdtw-org.git ../asdtw-org-trial
```

```bash
git -C ../asdtw-org-trial checkout 70db569
```

```bash
cp -R source ../asdtw-org-trial/trial
```

```bash
cp -R fonts shots ../asdtw-org-trial/trial/
```

以下的指令都在 `asdtw-org-trial` 資料夾執行。要預覽時先開伺服器，再打開 <http://localhost:8767/trial/>：

```bash
python3 authoring/serve.py 8767
```

## 檔案

- `tools/`：產生器、三版的模板與樣式、檢測工具。要改就改這裡。
- `shared/`：三版共用的底層樣式、閱讀設定與互動程式。
- `house/`、`paper/`、`street/`、`index.html`、`compare.css`、`shots/`：產物，不在這個資料夾，重新產生時會覆蓋。
- `fonts/`：標題用的字型子集，放在儲藏庫最上層，授權見 `fonts/OFL.txt`。

內容直接讀自現行網站的 HTML 與 `data/`，試作不會改動 `trial/` 以外的檔案。

## 改完之後

```bash
python3 trial/tools/build.py
```

如果印出「標題用字有變，請重產字型」，再執行下面這行，然後重跑一次 `build.py`。字型取自本機安裝的 Noto Sans CJK TC 與饅頭黑體，不會連網下載。

```bash
NODE_PATH=<有 fontkit 的 node_modules> node trial/tools/fonts.cjs <字型代號>
```

比較頁的截圖用 `node trial/tools/shots.cjs` 更新。

改好之後，把 `trial/tools/` 與 `trial/shared/` 複製回這個儲藏庫的 `source/`，再回到這個儲藏庫匯出網頁：

```bash
python3 tools/export.py ../asdtw-org-trial
```

## 檢測

先確認內容沒有漏。這一支不需要預覽伺服器，會把現行網站每一頁的文字、連結和圖片，拿去和三個版本比對。

```bash
python3 trial/tools/parity.py
```

另外三支要先開預覽伺服器，並用 `NODE_PATH` 指到有 `playwright-core`（與 `axe-core`）的 `node_modules`。

```bash
node trial/tools/audit.cjs house all
```

```bash
node trial/tools/contrast.cjs house all light,dark,high,phone
```

```bash
node trial/tools/keys.cjs house index,about,articles 1440,390
```

- `audit.cjs`：axe-core 加本站規則（點擊範圍 44px、320px 重排、字級最大、文字間距放寬、不得連到外部主機等）。
- `contrast.cjs`：比對畫面實際的像素，量每段文字的對比。axe 遇到花紋或圖片背景會略過，所以另外量。
- `keys.cjs`：用 Tab 走完整頁，檢查焦點看不看得見、有沒有卡住，並試主要操作。

## 選定版本之後

- 樣式照 `AGENTS.md` 的規則搬進 `assets/css/style.css`，色票與 `check.py` 的對比檢查一起換。
- `AGENTS.md` 寫字體只用系統字體，試作的標題用了本站自己提供的字型檔。要保留的話，先改規則與說明。
- 重做英文版、日文版、404 頁與文章的留言區。
- 改寫三語無障礙說明頁裡描述配色與閱讀設定的段落。
- 用螢幕閱讀器實測，並請社員試用。
