# 拭光 Shiguang

把一句回憶、照片、影片或聲音收進玻璃球，釘上一塊小鐵牌，放在樹林、台灣老家的巷子、雪地、海邊、沙漠或草原上。球會慢慢長青苔、生鏽、結冰。用手指把它擦亮，再走進球裡看。

網址：https://jchen0527.github.io/Memory_web_app/

## 怎麼玩

- **清潔**：按「清潔」，球會停在畫面中央。在球上來回摸是清潔，在球外拖曳是旋轉，摸球不會轉動。沒清乾淨也能走進去看，只是玻璃泡裡的回憶會有雜訊。
- **抓、丟**：平常直接拖曳球就是抓起來，甩出去就是丟；輕點走進球裡。
- **返回鍵**：一次退一層，退到主畫面再按會問要不要離開。
- **搖手機、傾斜手機**：球會在場景裡滾（需要 https；iPhone 第一次會詢問動作權限）。
- **舊度**：0 到 100% 的單一數字。放著往上加，一個月加滿就停（`js/world.js` 的 `FULL`）；清潔往下減；永遠從當下的狀態接著算。
- **球裡面**：文字、照片、影片、聲音各是一張卡片，點開、再點翻面，背面有卡背。沒清掉的比例會被雜訊蓋住。
- **第一次打開**：先取名字，從一顆空的球開始。沒有帳號，名字只存在這台裝置，分享時當作署名。
- **設定**：你的名字、音量（環境聲與音效分開）、備份與還原、定位重設（球回中央，並把目前拿手機的角度當水平）、動作感應的授權與開關。
- **畫面被手機收走**：3D 畫面的記憶體被收走時（白畫面加哭臉），會存好進度並原地接回；同時只留最近兩個空間在顯示記憶體。
- **場景**：球滾過會壓開草，在雪地和沙地留下痕跡；海面會動，日光和月光會在水上閃。點背景的小東西會有反應：老家的燈籠、抽風扇、招牌，樹林和雪地的樹；清潔時不會。
- **所有回憶**：所有的球堆在各場景的倉庫裡，可以搖、抓、丟；點一顆球再按「拿出來」就回到場景。按「加入最愛」會標上星號，出現在「我的最愛」，最多 10 顆。
- **分享回憶**：對方收到的就是它當下的樣子（天數、材質、清到哪裡）。只送名牌和文字，照片、影片與聲音不會離開這台裝置。

## 檔案

- `index.html`、`app.css`：介面
- `js/main.js`：資料、介面、收納、送球
- `js/world.js`：三個環境的名稱、舊化階段、聲音，天數與時刻的換算
- `js/moliang-kit.js`：WebGL2 引擎。場景是預先光追算好的光照與深度圖層，球在瀏覽器裡即時光追（折射、反射、陰影），並負責物理、草與雪痕、球的內部
- `js/envs.js`：每個場景的太陽方向、地面高度、障礙物
- `assets/`：場景圖層與材質。岩石、沙、樹皮、器物與球面的鏽、鹽殼、沙、雪取自 [Poly Haven](https://polyhaven.com) 的實拍掃描（CC0 公眾授權）；常春藤和藤壺由 `tools/skin/octa.py` 逐片長出來

### 模型分層（改模型時照這個原則）

- **場景**（`tools/scenes/e_<場景>.py`）：分成九層：地面・水、遠景、建築・洞壁、石頭、樹、花草、器物、小碎物、光。每層的物件和材質各自獨立，換一層不用動其他層。
  `ONLY=rocks` 只算石頭層，`HIDE=plants` 拿掉花草層，`SAVE=1` 另存成分好層的 Blender 檔。清單在 `tools/scenes/layers.py`。
- **球**：玻璃、名牌、裡面的回憶、外面長的東西各是一層。長的東西每一種各有自己的顏色圖與高度圖（`assets/skin_<種類>.webp`、`skin_<種類>_h.webp`），葉子和藤壺出現的先後在 `skin_aux.webp`；換一種只換那兩張。
- **引擎**（`tools/kit/`）：每個功能一個檔，由 `build.py` 依序組成 `js/moliang-kit.js`。
  Windows 的 Chrome 編譯大型著色器很慢（整張一起要一分多鐘，頁面會凍住），所以那裡改成分層畫：`split.py`。其他裝置照舊一次畫完，`tests/browser/layers.cjs` 逐點比對兩種畫法。改 `WORLD` 後兩種都要測。

- `js/store.js`：IndexedDB 存檔與送球代碼

- `js/backup.js`：備份與還原檔（讀進來的每一欄都重新檢查）
- `worker/`、`wrangler.jsonc`：Cloudflare 後端
- `scripts/build.mjs`：只把前端檔案放進 `dist/`，並產生安全標頭
- `tests/browser/`：瀏覽器測試；`tools/`：產生素材的程式

## 開發與部署

```
npm ci
npm run dev        # http://localhost:8787
node tests/browser/run.cjs backup.cjs   # 需要 Playwright
npm run deploy     # 部署到 Cloudflare
```

密鑰只放在 Cloudflare 的 Secrets，不要寫進這個專案。

## 聲音出處

- `assets/forest.m4a`：[Moodist](https://github.com/remvze/moodist) 的 `jungle`（該專案標示為 Pixabay Content License 或 CC0），加上 ESC-50 收錄的 CC0 錄音。
- `assets/reef.m4a`、`dune.m4a`、`alp.m4a`：Moodist 的 `waves`、`seagulls`、`wind`、`howling-wind`、`crickets`、`birds`、`wind-in-trees`、`beehive`（同上），做法在 `tools/sound/mix2.py`。
- `assets/city.m4a`：Moodist 的 `crowd`（同上），加上 ESC-50 收錄的 CC0 錄音。
- [ESC-50](https://github.com/karolpiczak/ESC-50) 只用了標為 CC0 的片段，原作者在 Freesound：
  [maphill](https://www.freesound.org/people/maphill/sounds/187201/)、[signorvaso](https://www.freesound.org/people/signorvaso/sounds/171281/)、[felix.blume](https://www.freesound.org/people/felix.blume/sounds/187549/)、[Bansemer](https://www.freesound.org/people/Bansemer/sounds/117293/)、[Everard](https://www.freesound.org/people/Everard/sounds/17808/)、[sagetyrtle](https://www.freesound.org/people/sagetyrtle/sounds/145774/)、[urupin](https://www.freesound.org/people/urupin/sounds/122616/)、[keweldog](https://www.freesound.org/people/keweldog/sounds/181132/)、[dwareing](https://www.freesound.org/people/dwareing/sounds/187769/)、[keweldog](https://www.freesound.org/people/keweldog/sounds/223127/)、[toiletrolltube](https://www.freesound.org/people/toiletrolltube/sounds/179496/)、[RutgerMuller](https://www.freesound.org/people/RutgerMuller/sounds/155858/)、[sagetyrtle](https://www.freesound.org/people/sagetyrtle/sounds/33658/)、[sagetyrtle](https://www.freesound.org/people/sagetyrtle/sounds/36164/)、[BranRainey](https://www.freesound.org/people/BranRainey/sounds/69165/)、[blaukreuz](https://www.freesound.org/people/blaukreuz/sounds/243726/)、[lmbubec](https://www.freesound.org/people/lmbubec/sounds/119455/)。

## 字型

全站只用一套：[Noto Sans TC 思源黑體](https://github.com/notofonts/noto-cjk)，SIL Open Font License 1.1（`assets/font/OFL-Noto.txt`），英文和數字用它自己的字。介面文字有改時，跑 `tools/fonts.py` 重做小字型檔。

## 成就與場景
- `js/awards.js`：成就頁。要加新成就，在 `groups()` 多放一筆，玻璃珠用 `tools/medals/medals.py` 做（珠色、圖案、玻璃、銅座分層），放在 `assets/medal/`
- `js/fog.js`：解鎖卡片；卡片上的球在 `assets/ball/`，由 `tests/browser/cutout.cjs` 和 `tools/medals/ball.py` 產生
- 上線版本由 `scripts/build.mjs` 產生：深度圖 `*_z.png` 轉成較小的無損 `.bin`（`scripts/depth.mjs`，`node tests/depth.mjs` 檢查數字完全一樣），每個 `assets/` 檔案的網址帶內容代碼，手機存 30 天。程式裡用到 `assets/` 一律包 `asset()`（`js/asset.js`）
- 省電：`tools/kit/calm.py`。視窗蓋著時 3D 停住（`kit.hush`）、資料沒變不重傳、手機拿穩就休息、省電模式（`kit.eco`）。`tests/browser/load.cjs` 量負擔，`calm.cjs` 測停住與恢復，`same.cjs` 比對改版前後的畫面
- 分享：文字在連結裡；照片、影片、聲音放在雲端，連結帶一把 30 天有效的鑰匙（`worker/src/share.js`，資料庫只存雜湊）。原主刪掉球，鑰匙就失效；收下時後端直接複製一份（`tests/browser/share.cjs`、`share2.cjs`）
- `js/hits.js`：碰撞聲，每種地面一行，分成重量、撞擊、碎屑、餘音四層，在瀏覽器裡合成，沒有用到錄音
- 選擇圖和解鎖圖（`assets/thumb/`）：`tools/scenes/shot.py` → `tests/browser/shot.cjs` → `tools/scenes/thumb2.py`
- 新手成就：`worker/src/unlock.js` 的 `FIRSTS`，介面文字在 `js/main.js` 的 `FIRST` 和 `js/awards.js` 的 `HOW`
- `js/strip.js`：可以左右滑的一排（場景、放在哪裡、解鎖卡片共用），場景再多也只有一排
