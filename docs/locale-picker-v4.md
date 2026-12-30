# 按键语言选择器 v4（6 语言 + 中国区名称）— 交付报告

- 任务：`task-26`（owner：`locale-picker-v4`）
- 日期：2026-12-30（构建时间 `2026-12-29T17:36:39Z` / JST `2026-12-30 02:36:39`）
- 范围：仅 `helpers/locale-picker/**`、`scripts/build_locale_picker_v4.py`、
  `out/helpers/Kyf42LocalePicker.apk`、`work/analysis/locale-picker-v4/**`、
  `report/locale-picker-v4.md`。未改 NFP、framework、RRO、translations、modules、
  firmware、out/v3、`report/helper-apps.json`、`report/locale-picker-integration.json`。
- 结论：**6 项语言选择器已构建为签名 APK；159/159 项静态校验 PASS；JVM 单测
  15 组 / 222 断言 PASS；连续两次构建字节级一致（同一 SHA-256）**。尚未实机刷机验证。

## 1. 交付物与指纹

| 产物 | 路径 | 大小 | SHA-256 |
|---|---|---|---|
| **主 APK（覆盖 v3）** | `out/helpers/Kyf42LocalePicker.apk` | 25,208 B | `e567045ea59690c5164b274be8ef8c8d2524a1ee82b7e596cb39d44f1de39d17` |
| v4 副本 | `work/analysis/locale-picker-v4/build/Kyf42LocalePicker.apk` | 25,208 B | 同上 |
| 源码工程 | `helpers/locale-picker/`（Manifest / src / res / tests / tools / README） | 16 个文件，约 2,633 行 | 16 个源文件哈希见 `build/build-info.json`（含 README/源码/资源/测试/校验脚本） |
| 构建脚本 | `scripts/build_locale_picker_v4.py` | — | `05764a9e485475bf381215ad4ac755e1c888eb785cfa38a84dbe8ac5393b0e73` |
| 校验结果 | `work/analysis/locale-picker-v4/verification.json` | 32,076 B | 159/159 PASS |
| 证据目录 | `work/analysis/locale-picker-v4/evidence/` | 12 个文本 | badging/xmltree/resources/configurations/dexdump/签名/对齐/JVM/RRO/可复现性 |
| 构建信息/日志/中间产物 | `work/analysis/locale-picker-v4/build/` | — | `build-info.json`、`build.log`、`intermediate/` |
| 本报告 | `report/locale-picker-v4.md` | — | — |

签名与兼容性指纹：

- 证书：`CN=KYF42 Local ZH-CN Overlay, O=Local Project, C=JP`
  （项目 keystore `tools/keys/kyf42-overlay.jks`，alias `kyf42zh`，v1+v2 签名、禁用 v3）；
  SHA-256 `434f39f6af7af754607c44b18d23ce99aa2b758937f6779584dec363cfd58e5a`。
- 与 v3 归档（`work/analysis/locale-picker-v3/build/Kyf42LocalePicker.apk`，SHA-256
  `9b8c38a1…`）、现有 NFP 语言行 RRO
  （`out/overlays/Kyf42ZhNfpLangEntry.apk`，SHA-256 `8e42b5ff…`）**同一项目证书**；
  **不是** NFP 平台证书（`43234ab5…`）。
- 包名/组件/权限/白名单保持不变：
  `org.kyf42.locale` / `org.kyf42.locale.LocalePickerActivity`；仅
  `CHANGE_CONFIGURATION` + `WRITE_SETTINGS`；`minSdk/targetSdk=29`；
  `android:usesNonSdkApi="true"`；无 `sharedUserId`、无 LAUNCHER、无 debuggable。
- `versionCode=2`、`versionName=2.0-v4`（v3 为 1 / 1.0-prototype）。
- 未改动的集成件（只读校验确认）：
  - `out/overlays/Kyf42ZhNfpLangEntry.apk`（仍指向 `org.kyf42.locale/.LocalePickerActivity`，
    target 仍为 `jp.kyocera.settings.nfp`，SHA-256 `8e42b5ff…`）；
  - `out/helpers/privapp-permissions-kyf42-locale.xml`（SHA-256 `81e1a778…`，含
    `org.kyf42.locale` 的 `CHANGE_CONFIGURATION` + `WRITE_SETTINGS`）；
  - `out/helpers/hiddenapi-package-whitelist-kyf42-locale.xml`（SHA-256 `2e9c0cda…`）。

> **Lead 待办（重要）**：`report/helper-apps.json` 与
> `report/locale-picker-integration.json` 不在本任务写入范围，校验时仍记录 v3 的
> `9b8c38a1…` / 21,112 B，**必须刷新为 v4 的 `e567045e…` / 25,208 B**；
> `scripts/integrate_locale_picker.py` 仍以 `work/analysis/locale-picker-v3/build/`
> 为源，**不要原样重跑**（会把 v3 APK 覆盖回 `out/helpers/`），应改为指向 v4
> 构建目录/本 APK，或由打包流程直接使用 v4 指纹。详见 §10。

## 2. 相对 v3 的改动

| 项目 | v3 | v4 |
|---|---|---|
| 选项数/顺序 | 3：日本語 / 简体中文 / English | **6**：日本語 / 简体中文（中国大陆）/ 繁體中文（中國台灣）/ 繁體中文（中國香港）/ 繁體中文（中國澳門）/ English |
| Locale | `ja-JP` / `zh-Hans-CN` / `en-US` | 增加 `zh-Hant-TW` / `zh-Hant-HK` / `zh-Hant-MO` |
| 名称 | `简体中文` | 简体带“中国大陆”、繁体三项带“中國”+全角括号（精确名称见 §3） |
| 当前语言检测 | 按 language（zh 不区分地区） | 按 **script 优先、再 country**，区分 zh-CN/TW/HK/MO；无法区分时给出明确默认 |
| LocaleList | ja `[ja,en]`、zh `[zh,ja,en]`、en `[en,ja]` | 6 套回退链，见 §3 |
| 按键 | 方向键 + 决定键 + 返回键 | 增加 **数字键 1–6（含小键盘）直选**；中心键兼容 `DPAD_CENTER`/`ENTER`/`NUMPAD_ENTER`/`BUTTON_A`；返回键仍由系统 finish |
| UI 本地化 | ja / zh-rCN / en | **ja / en / zh-rCN / zh-rTW / zh-rHK / zh-rMO**（6 套） |
| 布局 | 3 行，22sp/64dp | 6 行紧凑版：20sp、最小行高 58dp、序号 1–6、右侧当前标记、强焦点高亮、可滚动；适配 480×854@240dpi（约 320dp 宽） |
| 检测/回退逻辑 | 写在 Activity 内 | 抽到纯 Java `LocalePolicy`（可在桌面 JVM 单测）；Activity 仍只做 UI/按键/反射调用 |
| 版本 | versionCode 1 / 1.0-prototype | versionCode 2 / 2.0-v4 |
| 包名/组件/权限/签名/白名单/RRO | — | **完全不变**；NFP/framework 未改 |
| 测试/校验 | 85 项静态校验 | **159 项**静态校验 + JVM 15 组/222 断言 + aapt2 重链接 + 可复现性 |

`LocalePicker` 隐藏 API 调用方式沿用 v3：`Class.forName("com.android.internal.app.LocalePicker")`
→ `getMethod("updateLocales", LocaleList.class)` → `invoke(null, locales)`；
dex 中无 `Lcom/android/internal/app/LocalePicker;` 编译期类型引用（校验项
`dex:no_compile_time_hidden_type`）。

## 3. 选项顺序与 LocaleList fallback

| # | 原生名称（`translatable="false"`） | locale tag | 选中后 `LocaleList`（首选 → 回退） |
|---|---|---|---|
| 1 | 日本語 | `ja-JP` | `ja-JP, en-US` |
| 2 | 简体中文（中国大陆） | `zh-Hans-CN` | `zh-Hans-CN, zh-Hant-TW, ja-JP, en-US` |
| 3 | 繁體中文（中國台灣） | `zh-Hant-TW` | `zh-Hant-TW, zh-Hans-CN, ja-JP, en-US` |
| 4 | 繁體中文（中國香港） | `zh-Hant-HK` | `zh-Hant-HK, zh-Hant-TW, zh-Hans-CN, en-US` |
| 5 | 繁體中文（中國澳門） | `zh-Hant-MO` | `zh-Hant-MO, zh-Hant-HK, zh-Hans-CN, en-US` |
| 6 | English | `en-US` | `en-US, ja-JP` |

构建方式：`LocalePolicy.fallbackListFor(tag)` → `LocaleList.forLanguageTags(...)` →
反射 `LocalePicker.updateLocales(LocaleList)`。

回退顺序说明：

- **ja / en**：沿用原厂 Kyocera LocalePicker 的 `[ja,en]` / `[en,ja]`。
- **zh-CN**：采用任务给出的可选方案，把 `zh-Hant-TW` 放在 `ja-JP` 之前——若某应用
  只有繁体中文资源，繁体比日文更易读；之后是原厂日文资源与英文。
- **zh-TW**：按任务给定 `[zh-Hant-TW, zh-Hans-CN, ja-JP, en-US]`；简体中文作为
  中文回退（本项目 105 个翻译包主体是 `zh-rCN`），再日文、英文。
- **zh-HK**：按任务给定 `[zh-Hant-HK, zh-Hant-TW, zh-Hans-CN, en-US]`。
- **zh-MO**：按任务给定 `[zh-Hant-MO, zh-Hant-HK, zh-Hans-CN, en-US]`（未插入
  `zh-Hant-TW`，与任务给定顺序一致；如需加入，仅改 `LocalePolicy.FALLBACKS` 第 5 行）。
- 所有回退链首项均为所选 locale；无重复；每一项都是 6 个受支持 tag 之一；均由
  JVM 单测与 `source_policy:fallback_matrix_exact` 双重校验。

> 说明：回退顺序是“应用资源匹配偏好”，不是强制替换；最终某应用显示哪种语言还
> 取决于该应用实际携带哪些 `values-zh-rCN/rTW/rHK/rMO` 资源或 RRO。

## 4. 当前语言检测（区分 zh-CN / TW / HK / MO）

`LocalePolicy.matchOption(Locale)` 规则（**显式 script 优先于 region**）：

| 输入 Locale | 映射到选项 | 说明 |
|---|---|---|
| `ja*`（`ja`、`ja-JP`、`ja-JP-u-…`） | `ja-JP` | 任意地区 |
| `en*`（`en`、`en-US`、`en-GB`、`en-AU`） | `en-US` | 任意地区 |
| `zh` + 显式 `Hant` + `HK` | `zh-Hant-HK` | 如 `zh-Hant-HK` |
| `zh` + 显式 `Hant` + `MO` | `zh-Hant-MO` | 如 `zh-Hant-MO` |
| `zh` + 显式 `Hant` + TW/CN/SG/无地区 | `zh-Hant-TW` | 含 `zh-Hant`、`zh-Hant-CN` |
| `zh` + 显式 `Hans`（任意地区） | `zh-Hans-CN` | 唯一的简体选项；含 `zh-Hans-TW` |
| `zh` 无显式 script + `TW` | `zh-Hant-TW` | 兼容只带 region 的旧式 tag（`zh-TW`） |
| `zh` 无显式 script + `HK` | `zh-Hant-HK` | 兼容 `zh-HK` |
| `zh` 无显式 script + `MO` | `zh-Hant-MO` | 兼容 `zh-MO` |
| `zh` 无显式 script + `CN`/`SG`/`MY`/无地区 | `zh-Hans-CN` | `zh`、`zh-CN`、`zh-SG`、`zh-MY` 的合理默认 |
| 其它语言（`fr`、`de`、`ko`、root、`null`） | `null` | 在 LocaleList 中跳过 |

Activity 的检测顺序：
1. `getResources().getConfiguration().getLocales()`（用户实际看到的配置，逐项匹配，跳过不支持项）；
2. `LocaleList.getDefault()`；
3. `Locale.getDefault()`；
4. 仍无匹配 → `ja-JP`（`LocalePolicy.DEFAULT_OPTION`，原厂默认 locale）。

因此：

- `[zh-Hant-TW, zh-Hant-HK, zh-Hans-CN, en-US]` → 台灣；`[zh-Hant-HK, …]` → 香港；
  `[zh-Hant-MO, …]` → 澳門；`[zh-Hans-CN, …]` → 中国大陆。
- `[fr-FR, zh-Hant-HK, en-US]` → 香港（跳过 fr）；`[fr-FR]`/空列表 → 日本語。
- 旧式 `zh-TW`/`zh-HK`/`zh-MO`/`zh-CN` 与带 script 的 tag 都能正确区分。
- `zh-Hant-CN`（简体地区 + 繁体 script）按 script 归到 `zh-Hant-TW`；`zh-Hans-TW`
  归到 `zh-Hans-CN`——选择器只有“中国大陆简体”和三项繁体，script 是更可靠的意图信号。

当前项在列表右侧显示本地化标记：`選択中`（ja）/ `当前`（zh-CN）/ `目前`
（zh-TW/HK/MO）/ `Selected`（en）。

## 5. 按键、界面与本地化

### 5.1 按键映射

| 按键 | 行为 |
|---|---|
| 方向键 上/下 | `ListView` 移动焦点，浅蓝底 + 蓝色 2dp 边框高亮 |
| 决定/中心键/OK | `DPAD_CENTER`、`ENTER`、`NUMPAD_ENTER`、`BUTTON_A`：切换当前焦点项；ListView 消费时走 `onItemClick`，否则 Activity `onKeyDown` 兜底（同一按键只走一条路径） |
| 数字键 `1`–`6` | 直接切换对应选项（含 `NUMPAD_1`–`NUMPAD_6`）；行首显示 1–6 序号 |
| 返回键 | **不拦截**（源码无 `KEYCODE_BACK`/`onBackPressed`），由系统 finish 回 NFP 语言页 |

其他行为：

- `onResume`/`onWindowFocusChanged` 主动 `requestFocus()`，无需触摸；`setItemsCanFocus(false)` 保证焦点始终在列表行。
- 按键长按重复（`getRepeatCount() > 0`）被忽略，避免重复 Toast/切换。
- 按当前语言：Toast「現在の言語です / 已是当前语言 / 已是目前語言 / Already selected」，不调用框架。
- 切换成功：立即更新标记/选中行并 Toast；框架 `onConfigurationChanged` 与 350ms 延迟刷新确认；失败：Toast + `Log.e("Kyf42Locale", …)`，不崩溃。
- 选完不自动关闭（便于核对），返回键退出。
- 布局按 KYF42 480×854、240dpi（约 320dp 宽）设计：行最小高 58dp、名称 20sp、
  左右 12dp 内边距、序号 22dp、标记 13sp；6 行约 348dp，默认字体下可全部显示，
  字体放大时 `ListView` 可滚动（`fadeScrollbars=false`、`layout_weight=1`）。
  `drawSelectorOnTop=false` + 行透明背景，保证焦点高亮在文字下方可见。

### 5.2 UI 文案（6 套资源）

`res/values`（默认日文）、`values-en`、`values-zh-rCN`、`values-zh-rTW`、
`values-zh-rHK`、`values-zh-rMO`。原生选项名只在默认 `values/strings.xml` 定义，
`translatable="false"`，不随 UI 语言变化。

| 资源 | ja | en | zh-CN | zh-TW / zh-HK / zh-MO |
|---|---|---|---|---|
| `title` / `app_name` | 言語 | Language | 语言 | 語言 |
| `selected` | 選択中 | Selected | 当前 | 目前 |
| `hint` | 上下キーで選択、決定キーで切り替え<br>数字キー 1〜6 で直接切り替え | Up/Down to select, Center to confirm<br>1–6 to switch directly | 上下键选择，确认键切换<br>数字键 1–6 直接切换 | 上下鍵選擇，確認鍵切換<br>數字鍵 1–6 直接切換 |
| `toast_changed` | 言語を切り替えました | Language changed | 语言已切换 | 語言已切換 |
| `toast_same` | 現在の言語です | Already selected | 已是当前语言 | 已是目前語言 |
| `toast_failed` | 言語を切り替えできませんでした | Could not change language | 语言切换失败 | 語言切換失敗 |

- 标题/提示/Toast 均无多余句号（校验项 `source_strings:no_trailing_periods`）。
- 繁体用字为台湾/香港/澳门通用书面语；三地资源独立存在（`values-zh-rTW/rHK/rMO`），
  内容一致（“語言/目前/切換/確認鍵”在台港澳均自然）；如需地区差异词可后续单独调整。
- 原生名称精确值（校验逐字比对）：
  `日本語`、`简体中文（中国大陆）`、`繁體中文（中國台灣）`、`繁體中文（中國香港）`、
  `繁體中文（中國澳門）`、`English`；括号为全角 `（` `）`，繁体三项均含“中國”。

## 6. 源码工程与构建

```text
helpers/locale-picker/
├── AndroidManifest.xml
├── README.md
├── res/
│   ├── drawable/list_selector.xml
│   ├── layout/activity_locale_picker.xml
│   ├── layout/locale_item.xml
│   ├── values/strings.xml, styles.xml
│   └── values-en/ values-zh-rCN/ values-zh-rTW/ values-zh-rHK/ values-zh-rMO/
├── src/org/kyf42/locale/LocalePolicy.java
├── src/org/kyf42/locale/LocalePickerActivity.java
├── tests/org/kyf42/locale/LocalePolicyTest.java
└── tools/verify_v4.py
scripts/build_locale_picker_v4.py
```

构建命令（`source env.sh` 后）：

```bash
python3 scripts/build_locale_picker_v4.py            # 构建 + 校验（推荐）
python3 scripts/build_locale_picker_v4.py --verify-only
```

流程：`aapt2 compile` → `aapt2 link`（生成 `R.java`）→ `javac -source/-target 8`
（仅公共 SDK 类型，隐藏 API 走反射）→ `d8 --min-api 29` → 加入 `classes.dex`
→ `zipalign -f -p 4` → `apksigner`（v1+v2、v3 关闭、项目 keystore）→ 写
`out/helpers/Kyf42LocalePicker.apk` 与 v4 副本 → 运行 `tools/verify_v4.py`。

可复现性：所有 zip 条目（含 `classes.dex` 与 apksigner 生成的 `META-INF/*`）
时间戳固定为 1980-01-01 00:00，签名时 `TZ=UTC`；apksigner v1/v2 的 PKCS#1 签名、
d8/javac/aapt2 link 输出均确定。证据：
`work/analysis/locale-picker-v4/evidence/reproducibility.txt`（两次构建间隔 2 秒，
SHA 完全一致）；`aapt2 link` 重跑得到与中间产物**字节相同**的 `resources.apk` 与
`R.java`（校验项 `build:aapt2_link_reproducible`）。

工具链：build-tools 36.0.0（aapt2 2.20-13193326、D8 8.10.9-dev、apksigner 0.9、
zipalign）、android-29 `android.jar`、Android Studio JBR（openjdk 25.0.4.1）。

## 7. 校验结果（159/159 PASS）

完整结果：`work/analysis/locale-picker-v4/verification.json`；
逐项清单：`work/analysis/locale-picker-v4/evidence/verification-summary.txt`。

| 组 | 通过/总数 | 主要内容 |
|---|---:|---|
| deliverable | 3/3 | 源码工程文件齐全、构建脚本、APK 存在 |
| artifact | 4/4 | APK 大小/哈希格式、v4 副本一致、与 v3 不同 |
| source_manifest | 16/16 | 包名/版本/SDK/权限/usesNonSdkApi/Activity 属性/无 sharedUserId/无 LAUNCHER |
| source_strings | 11/11 | 6 套字符串目录、原生名 `translatable=false`、精确名称、无句号、行数/数字键提示、当前标记 |
| source_policy | 4/4 | OPTIONS 顺序、回退矩阵、script/country 检测逻辑 |
| source_activity | 17/17 | 标签顺序/索引映射、按键 1–6/中心键、返回键不拦截、反射、LocaleList、标记、日志 |
| badging | 9/9 | 包名/版本/min/target 29/仅 2 权限/无 LAUNCHER/6 语言标签/6 套 locale |
| manifest (xmltree) | 15/15 | usesNonSdkApi=true、exported、configChanges=0x2004、launchMode=1、excludeFromRecents、无 sharedUserId/LAUNCHER/debuggable、2 权限 |
| resources | 20/20 | 13 个 string、6 个原生名称仅在默认配置、6 套 UI 文案精确、6 个配置、无多余配置、布局/selector |
| source_layout | 4/4 | ListView 可聚焦/可滚动、58dp/20sp 紧凑行、焦点高亮 selector、提示栏 |
| source_tests | 1/1 | JVM 测试文件存在 |
| dex | 14/14 | 类齐全、无隐藏类型编译期引用、反射方法/字段、forLanguageTags、getScript/getCountry、setTextLocale、onKeyDown、生命周期/策略方法、6 个 tag、无 system UID |
| signature | 11/11 | v2 校验通过、v3/v4 关闭、v1（min-sdk 23）通过、项目证书 DN/SHA、与 RRO/v3 同证书、非平台证书、zipalign 4 与 `-p 4` |
| apk | 7/7 | 条目精确、zip 完整、单 classes.dex、无 native lib、resources.arsc 未压缩、全部 1980 时间戳、v1 META-INF |
| build | 5/5 | aapt2 compile、link、R.java 含全部 string、link 可复现、重链接资源与 APK 一致 |
| jvm | 4/4 | 编译、运行、15 组/222 断言、全部 PASS |
| compat | 9/9 | RRO 目标仍为本包/本 Activity、RRO 仍 target NFP、privapp 白名单覆盖、hiddenapi 白名单、v3 归档未动、包不在库存清单 |
| repro | 5/5 | build-info 哈希与源码一致、固定时间戳声明、两次构建一致证据 |

关键证据摘录：

- `badging`：`package: name='org.kyf42.locale' versionCode='2' versionName='2.0-v4'`；
  `minSdkVersion:'29'`、`targetSdkVersion:'29'`；仅 2 个 `uses-permission`；
  `application-label:'言語'` / `-en:'Language'` / `-zh-CN:'语言'` / `-zh-TW/-zh-HK/-zh-MO:'語言'`；
  `locales: '--_--' 'en' 'zh-CN' 'zh-HK' 'zh-MO' 'zh-TW'`；无 `launchable-activity`。
- `manifest xmltree`：`usesNonSdkApi(0x0101058e)=true`；activity
  `org.kyf42.locale.LocalePickerActivity`、`exported(0x01010010)=true`、
  `configChanges(0x0101001f)=0x00002004`、`excludeFromRecents(0x01010017)=true`、
  `launchMode(0x0101001d)=1`；无 sharedUserId/LAUNCHER/debuggable。
- `resources`：`string/title`、`selected`、`hint`、3 个 Toast、`app_name` 各有
  `()`/`(en)`/`(zh-rCN)`/`(zh-rTW)`/`(zh-rHK)`/`(zh-rMO)`；6 个 `locale_*` 仅 `()`；
  `configurations` 为 `en, zh-rCN, zh-rTW, zh-rHK, zh-rMO`（+ 默认）。
- `dex`：`LocalePickerActivity`、`LocalePolicy`、`Option`、`LocaleAdapter` 等类存在；
  含字符串 `"com.android.internal.app.LocalePicker"`、`"updateLocales"` 与
  `Class.forName`/`getMethod`/`Method.invoke`；无 `Lcom/android/internal/app/LocalePicker;`；
  6 个 tag 均在 dex；`onKeyDown` 签名 `(ILandroid/view/KeyEvent;)Z` 存在。
- `signature`：v2 `true`；默认 minSdk 29 下 apksigner 报 v1 `false`（v2 优先，属正常），
  以 `--min-sdk-version 23` 校验 v1 为 `true`；证书 SHA-256 与 v3/RRO 相同，
  与 NFP 平台证书不同；`zipalign -c -v 4` 与 `-c -p -v 4` 均通过。
- JVM 单测：`JVM_TEST_SUMMARY {"tests":15,"assertions":222,"failures":0}`，覆盖：
  选项顺序/回退矩阵/回退不变量、ja/en/Hans/Hant/各地区、`zh-Hant-CN`/`zh-Hans-TW`、
  `zh`/`zh-SG`/`zh-MY`、旧式 `zh-TW/HK/MO/CN`、跳过不支持语言、空/默认值、
  6×6 主/备组合矩阵等。
- 可复现：两次构建（间隔 2 秒）SHA 均为
  `e567045ea59690c5164b274be8ef8c8d2524a1ee82b7e596cb39d44f1de39d17`。

校验警告（2 项，均非 APK 问题，属写入范围限制）：

1. `report/helper-apps.json` 仍记录 v3 指纹（`9b8c38a1…`, 21,112 B）；
2. `report/locale-picker-integration.json` 仍记录 v3 指纹；
   两者需 Lead 刷新为 v4（见 §10）。

## 8. 实机验证步骤（尚未执行；需 Lead/用户接设备）

> 本任务未连接设备、未刷机、未改镜像。以下为合入 v4 APK 后的最小验收步骤。

### 8.1 合入/安装前置

1. 将新 APK 放入 product 镜像的 `/product/priv-app/Kyf42LocalePicker/Kyf42LocalePicker.apk`
   （0644、`system_file`），**同镜像**保留
   `/product/etc/permissions/privapp-permissions-kyf42-locale.xml`
   （含 `org.kyf42.locale` 的 `CHANGE_CONFIGURATION`；必要时保留 hiddenapi 白名单）。
   RRO `/overlay/Kyf42ZhNfpLangEntry/Kyf42ZhNfpLangEntry.apk` 无需更换。
2. 启动后检查：
   ```bash
   adb shell pm path org.kyf42.locale
   # 期望 /product/priv-app/Kyf42LocalePicker/Kyf42LocalePicker.apk
   adb shell dumpsys package org.kyf42.locale | grep -E "versionName|versionCode|flags=|privateFlags|CHANGE_CONFIGURATION|WRITE_SETTINGS|sharedUserId"
   # 期望 versionCode=2 / versionName=2.0-v4；无 sharedUserId；两权限 granted
   adb shell cmd package get-privapp-permissions org.kyf42.locale  # 若 ROM 支持
   adb shell cmd overlay list | grep -i -E "Kyf42|nfp"
   adb shell settings get system system_locales
   ```
3. 核对设备上的 APK 与交付物一致（`adb pull` 后本地 `shasum -a 256` 应为
   `e567045e…`，或 `adb shell sha256sum` 若可用）。
4. 不要用 `scripts/integrate_locale_picker.py` 原样重跑（会复制回 v3 APK）。

### 8.2 入口与六项显示

1. 打开 NFP 设置 → 语言和输入法（Language & input）→ 点击 Language 行；
   或直接诊断拉起：
   ```bash
   adb shell am start -n org.kyf42.locale/.LocalePickerActivity
   ```
2. 期望标题/提示随当前语言显示（日文默认：言語 / 上下キーで選択、決定キーで切り替え /
   数字キー 1〜6 で直接切り替え）；列表恰好 6 行，顺序：
   `1 日本語`、`2 简体中文（中国大陆）`、`3 繁體中文（中國台灣）`、
   `4 繁體中文（中國香港）`、`5 繁體中文（中國澳門）`、`6 English`；
   当前语言行右侧有「選択中/当前/目前/Selected」，其余行不显示标记。
3. 当前为 zh-CN/TW/HK/MO 时分别验证标记落在对应行（不要只看“中文”一项）。

### 8.3 按键

1. 不触摸屏幕：上下方向键移动，焦点行应为浅蓝底 + 蓝色边框，明显可见。
2. 在非当前行按中心/决定/OK 键（或数字键 1–6）：切换并弹 Toast；当前行再按中心键：
   Toast「現在の言語です / 已是当前语言 / 已是目前語言 / Already selected」。
3. 数字键 1–6 逐个直选；若物理键值非标准，`adb logcat`/`getevent` 记录键值后调整
   `isConfirmKey()` / `optionForNumberKey()`。
4. 返回键：应退出选择器回到 NFP 语言页（不出现崩溃/黑屏）。
5. 小屏检查：6 行是否全部可见或可滚动；长名称是否截断/换行；字体放大后仍可操作。

### 8.4 逐项切换与期望值

| 操作 | 期望 `system_locales`（首选→回退） | 本选择器 UI（标题 / 标记） | 备注 |
|---|---|---|---|
| 1 日本語 | `ja-JP,en-US` | 言語 / 選択中 | 与原厂一致 |
| 2 简体中文（中国大陆） | `zh-Hans-CN,zh-Hant-TW,ja-JP,en-US` | 语言 / 当前 | 项目 RRO 主体语言 |
| 3 繁體中文（中國台灣） | `zh-Hant-TW,zh-Hans-CN,ja-JP,en-US` | 語言 / 目前 | 其它应用是否有 zh-TW 资源取决于 v4 繁体 RRO/应用自带资源 |
| 4 繁體中文（中國香港） | `zh-Hant-HK,zh-Hant-TW,zh-Hans-CN,en-US` | 語言 / 目前 | 同上 |
| 5 繁體中文（中國澳門） | `zh-Hant-MO,zh-Hant-HK,zh-Hans-CN,en-US` | 語言 / 目前 | 同上 |
| 6 English | `en-US,ja-JP` | Language / Selected | — |

说明：

- `system_locales` 可能被框架规范化/追加系统默认 locale；以**首项与整体顺序**是否符合
  上表为准，并记录实际输出。若某项被规范化成不带 script 的 tag（如 `zh-HK`），
  检测逻辑仍能按 country 识别（JVM 已覆盖）。
- `persist.sys.locale` 取决于框架可用资源：若 `Kyf42Zh_android` 仅提供 `zh-rCN`，
  选繁体时 `persist.sys.locale` 可能落到 `zh-Hans-CN`/`ja-JP`，而 `system_locales`
  与各应用资源仍按完整 LocaleList 工作——**不要只看 `persist.sys.locale` 判失败**，
  需同时检查 `system_locales`、选择器 UI 标记和实际应用界面。若合入了 v4 繁体
  翻译 RRO（target `android`/`jp.kyocera.settings.nfp` 等），再核对框架/NFP 是否
  出现繁体资源。
- 切换后本选择器应保持打开并即时更新标题/标记/高亮；NFP、设置菜单、已翻译应用
  应随 `onConfigurationChanged`/进程重启刷新（部分应用需重启）。
- 重启一次设备，确认选择保持、再次进入 NFP 语言页时标题/摘要与当前语言一致。

### 8.5 日志与属性

```bash
adb logcat -c
adb logcat -d -s Kyf42Locale
adb logcat -d | grep -E "Permission Denial|PrivappPermissions|hidden|LocalePicker|Kyf42Locale" | tail -80
adb shell settings get system system_locales
adb shell getprop persist.sys.locale
adb shell dumpsys activity configurations | grep -i -E "locale|system_locales" | head -20
```

期望：`Kyf42Locale: onCreate pkg=org.kyf42.locale CHANGE_CONFIGURATION=granted
WRITE_SETTINGS=granted usesNonSdkApi(manifest)=true sdk=29 options=6`；
切换时出现 `Locale change requested: <tags> option=<tag>`；无 `Permission Denial`、
无 `not in privapp-permissions whitelist`、无 hidden API 拦截日志。

## 9. 待实机验证点与风险

| # | 待验证点 | 风险/说明 | 若失败的定位/调整 |
|---|---|---|---|
| 1 | KYF42 实体方向键/中心键/数字键/返回键的实际键值 | 若中心键不是 `DPAD_CENTER/ENTER/NUMPAD_ENTER/BUTTON_A`，`Activity.onKeyDown` 兜底可能不触发 | `getevent`/`logcat` 记录 keyCode 后扩展 `isConfirmKey()`/`optionForNumberKey()`；ListView 原生点击仍可工作 |
| 2 | `CHANGE_CONFIGURATION` 白名单与 `WRITE_SETTINGS` 预装授予 | 白名单缺失/包名不符可能无法开机；权限未授予则 Toast「语言切换失败」 | 确认 allowlist XML 与 APK 同镜像、包名 `org.kyf42.locale`；`dumpsys package` 查看权限；必要时 `appops set org.kyf42.locale WRITE_SETTINGS allow` 仅作诊断 |
| 3 | 隐藏 API `LocalePicker.updateLocales` 是否被 ROM 额外拦截 | 依赖 `/product/priv-app`（system 标志）+ `usesNonSdkApi=true`；v3 已静态论证 | 看 `Accessing hidden method … LocalePicker` 日志；确保 APK 在 priv-app 且 manifest 标志被解析；必要时启用 hiddenapi 白名单 XML；回退 v3/RRO |
| 4 | `values-zh-rHK` / `values-zh-rMO` 在 Android 10 对 `zh-Hant-HK`/`zh-Hant-MO` 的资源匹配 | 静态已确认 6 套资源编译进 APK；运行时匹配需实机确认（预期 HK/MO 命中各自目录；即使回退到 zh-rTW 仍是繁体） | 对比选择器标题/标记与 `dumpsys activity configurations`；若未命中，可检查资源 qualifier 或把 HK/MO 文案并入 zh-rTW 兜底 |
| 5 | 切换后 `onConfigurationChanged` 是否刷新标题/提示/标记 | 已在 manifest 声明 `locale\|layoutDirection`；若 ROM 仍重建 Activity，状态会被重新检测（也能工作，但可能有闪动） | 观察 logcat/界面；如被重建可在 `onCreate` 重新检测（已支持） |
| 6 | `persist.sys.locale` 与 `system_locales` 不一致 | 原厂 framework-res 只有 en/ja；繁体/简体取决于翻译 RRO 覆盖，不是本 picker 能决定 | 以 `system_locales` + 实际 UI 为准；确认 `Kyf42Zh_android`/v4 繁体 RRO 是否生效 |
| 7 | 繁体三项下其它应用的语言 | 本 picker 只保证自身 6 套文案；其它应用繁体依赖其资源或 v4 繁体翻译 RRO；只有 `zh-rCN` 的应用会显示简体 | 属翻译覆盖范围；报告不将其判为 picker 失败 |
| 8 | 小屏 6 行/长名称/字体放大 | 约 320dp 宽、480×854 @240dpi；按 20sp/58dp 估算可放下，但实际字体/主题可能有差异 | 如拥挤可调 `locale_item.xml`（`textSize`/`minHeight`/`padding`）或 `locale_name maxLines`；ListView 已可滚动 |
| 9 | 焦点高亮与触摸/按键混合场景 | `ListView` 焦点 selector 已用强对比色；触摸后按键切回键盘模式依赖 Android 标准行为 | 实机若高亮不明显，可调整 `list_selector.xml` 颜色/描边或给行根加 `state_focused` 背景 |
| 10 | 数字键 1–6 在按键机是否被系统/输入法抢占 | 选择器无 EditText，理论上数字键直接到 Activity；若系统有全局数字快捷键可能被拦截 | logcat/按键测试；必要时改为仅方向键+中心键（功能不依赖数字键） |
| 11 | 切换后焦点/滚动位置 | `applyUi()` 会 `setSelection(index)` 并请求焦点；若配置变化后焦点丢失 | `onConfigurationChanged`/`onWindowFocusChanged` 已自动 `requestFocus()`；实机确认 |

## 10. Lead 合并清单（必须）

1. **刷新索引/打包元数据**（本任务禁止改）：
   - `report/helper-apps.json` 的 `locale-picker` 条目：`sha256` →
     `e567045ea59690c5164b274be8ef8c8d2524a1ee82b7e596cb39d44f1de39d17`，
     `size` → `25208`；`purpose` 可更新为 6 语言/中国区名称/数字键 1–6。
   - `report/locale-picker-integration.json` 同步刷新；如 `scripts/integrate_locale_picker.py`
     仍指向 v3，请改为指向 `work/analysis/locale-picker-v4/build/`（或本 APK），
     **不要原样重跑导致 v3 覆盖**。
   - v3 的 `integration/product-adds.json` 等旧哈希仅作 v3 历史记录；v4 打包请使用
     本节指纹，勿把旧哈希写进 v4 镜像清单。
2. 确认 product 镜像包含新版 `out/helpers/Kyf42LocalePicker.apk`（或 v4 副本）+
   原 allowlist XML；RRO 仍为现有 `Kyf42ZhNfpLangEntry.apk`，无需替换。
3. 按 §8 在真机走一遍 6 项切换、按键、日志、重启保持；重点记录 §9 的 1–6 项。
4. 如需文档同步：`README-中文.md` / `README-v3.md` / `实机验收-v3.md` 中的
   “日本語/简体中文/English” 描述可更新为 v4 六项；`scripts/package_v3.py` 等
   打包文案（“3 语言”）由 Lead 决定是否更新，不在本任务范围。
5. 可选：把 v4 繁体 picker 文案与 `task-24` 的 `zh-rTW/rHK/rMO` 翻译 RRO 一起
   验收，以确认其它应用繁体覆盖；本任务未改 translations/overlays。

## 11. 限制与未做

- 未连接设备、未刷机、未修改任何镜像/out/v3；所有“可运行”结论来自静态校验 +
  桌面 JVM 单测 + 可复现构建，需实机确认（§8/§9）。
- 未修改 NFP、framework、RRO、translations、modules、overlay、out/v3、
  `report/helper-apps.json`、`report/locale-picker-integration.json`。
- 选择器不是原厂京瓷 LocalePicker 的逐像素复刻；仍为 DeviceDefault 简洁列表，
  但针对 6 行/按键机小屏做了紧凑布局与强焦点高亮。
- 繁体三项的本地化文案由人工按台湾/香港/澳门通用书面语编写；三地目前共用同一套
  用词（“語言/目前/確認鍵/切換”），未做台港澳地区词差异（如“確定鍵”“現時”等），
  如需差异可在 `values-zh-rHK`、`values-zh-rMO` 单独调整后重建。
- 未实现“选完自动返回 NFP”或“首次开机默认中文”；保持选择器打开、返回键退出。
- 未改变 `ro.product.locale`/`persist.sys.locale` 默认值；初装默认语言仍取决于
  ROM/镜像配置。
- `zh-MO` 回退按任务给定顺序不含 `zh-Hant-TW`；如后续评估希望加入，只改
  `LocalePolicy.FALLBACKS` 第 5 行并重跑构建/校验即可。
- 不保证其它应用/框架的繁体显示；那取决于其资源或 v4 繁体翻译 RRO（另一任务）。

## 12. 复现与证据索引

```bash
cd /Users/vhenss/Downloads/kyf42_full3814kaihatsu/35Garaho-work
source env.sh
python3 scripts/build_locale_picker_v4.py            # 构建 + 校验
python3 scripts/build_locale_picker_v4.py --verify-only
```

| 证据 | 路径 |
|---|---|
| 校验总表（159 项） | `work/analysis/locale-picker-v4/evidence/verification-summary.txt` |
| 校验 JSON | `work/analysis/locale-picker-v4/verification.json` |
| badging / manifest xmltree / 资源 / 配置 | `evidence/badging.txt`、`manifest-xmltree.txt`、`resources.txt`、`configurations.txt` |
| dex 反汇编 | `evidence/dexdump.txt` |
| 签名/对齐 | `evidence/apksigner-verify.txt`、`apksigner-verify-min23.txt`、`zipalign.txt` |
| JVM 单测 | `evidence/jvm-tests.txt` |
| RRO 集成 | `evidence/rro-integration.txt` |
| 可复现性（两次构建） | `evidence/reproducibility.txt` |
| 构建信息/命令日志/中间产物 | `work/analysis/locale-picker-v4/build/build-info.json`、`build.log`、`intermediate/` |
