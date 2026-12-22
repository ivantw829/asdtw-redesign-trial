# asdtw.org 設計試作

[福爾摩沙自閉大公社](https://asdtw.org/)網站的三個設計試作，2026 年 12 月 22 日製作。**這不是正式網站**，每一頁都標了 `noindex`。

線上看：<https://ivantw829.github.io/asdtw-redesign-trial/>

| 版本 | 構想 | 這一版才有的 |
| --- | --- | --- |
| [屋裡](https://ivantw829.github.io/asdtw-redesign-trial/house/) | 整個網站是一間屋子，導覽就是平面圖，紅點是目前的位置 | 文章排成書架，書背越厚要讀越久；家具圖案可以收起來 |
| [紙上](https://ivantw829.github.io/asdtw-redesign-trial/paper/) | 整個網站是一疊色紙，首頁就是傳單 | 標語直排放到最大，行動紀錄像海報；標題可以改橫排，紙色可以固定成一種 |
| [路上](https://ivantw829.github.io/asdtw-redesign-trial/street/) | 整個網站是一條路，導覽是路線圖，黃線帶你走到內容 | 文章可以照有多少時間來挑，長的頁面可以一次只看一段 |

每版 62 頁，內容取自當天的 asdtw.org，之後不會跟著更新，請以正式網站為準。

## 怎麼看

從比較頁開始，點截圖就能進到各版。每一頁最上面可以切換版本，「閱讀設定」可以改字級和配色。

要在自己的電腦上看，下載後在這個資料夾執行下面這行，再打開 <http://localhost:8000/>。這個簡易伺服器不會自動補 `.html`，所以首頁以外的站內連結要在線上版才點得通。

```bash
python3 -m http.server 8000
```

## 無障礙檢查

檢查過的：

- axe-core 與自訂規則：每版 62 頁，各用 10 種情況，包括深色、高對比、最大字級、手機和 320 像素寬。
- 文字對比：一般文字至少 7:1，大字至少 4.5:1。
- 主要頁面只用鍵盤操作，以及用 Chrome 模擬的強制色彩。
- Safari 的引擎（WebKit）：每一頁都開過，沒有橫向捲動。

還沒做的：

- 沒有用螢幕閱讀器實際聽過，也沒有請社員試用。
- 沒有在 Firefox 和實體手機上看過。
- 英文版、日文版、404 頁和文章留言區沒有重做，語言連結會回到正式網站。
- 無障礙說明頁裡描述配色的文字，還是正式網站的內容。

## 檔案

- `index.html`：三版比較頁。
- `house/`、`paper/`、`street/`：三個版本。
- `shared/`、`fonts/`、`shots/`、`assets/`：共用程式、標題字型、比較頁截圖、圖片。
- `tools/export.py`：匯出程式。

網頁都是產物，不要直接改。產生器在 [asdtw-org 的 `style/redesign-trial` 分支](https://github.com/ivantw829/asdtw-org/tree/style/redesign-trial/trial)，改完之後重新匯出：

```bash
python3 tools/export.py <asdtw-org 的資料夾>
```

## 授權

與 [asdtw-org](https://github.com/ivantw829/asdtw-org#授權) 相同：

| 範圍 | 授權 |
| --- | --- |
| 網站原始碼（HTML 結構、CSS、JavaScript、匯出程式） | [MIT](LICENSE) |
| 文章（各版的 `articles/`） | [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/deed.zh-hant)，著作權屬各篇作者，以社群名義發表的文章屬福爾摩沙自閉大公社 |
| 綱領、標誌與其他品牌素材、各頁文案 | 福爾摩沙自閉大公社保留所有權利；所有繪師皆不接受 AI 二次創作 |
| 標題字型（`fonts/`） | 不屬於以上授權，另採 [SIL Open Font License](fonts/OFL.txt) |
| 另開新視窗圖示（`assets/img/icons/external-link.svg`） | 取自 [Feather Icons](https://github.com/feathericons/feather)，MIT，Copyright (c) 2013-2017 Cole Bemis |
