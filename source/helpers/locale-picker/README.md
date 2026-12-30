# KYF42 按键语言选择器 v4（`org.kyf42.locale`）

源码工程：6 个语言选项（日本語 / 简体中文（中国大陆）/ 繁體中文（中國台灣）/
繁體中文（中國香港）/ 繁體中文（中國澳門）/ English），按键机友好、本地化 UI、
精确区分中文地区。详细改动、校验结果与实机验收点见
[`docs/locale-picker-v4.md`](../../../docs/locale-picker-v4.md)。

> 包名 `org.kyf42.locale`、Activity `org.kyf42.locale.LocalePickerActivity`、
> 权限、`usesNonSdkApi`、签名与 v3 完全兼容；NFP 语言行 RRO 不需要改动
> （仍指向本 Activity）。本工程只替换 `out/helpers/Kyf42LocalePicker.apk`。

## 1. 六个选项与 LocaleList

| # | 原生名称（`translatable="false"`） | locale tag | 选中后写入的 LocaleList（首选 → 回退） |
|---|---|---|---|
| 1 | 日本語 | `ja-JP` | `ja-JP, en-US` |
| 2 | 简体中文（中国大陆） | `zh-Hans-CN` | `zh-Hans-CN, zh-Hant-TW, ja-JP, en-US` |
| 3 | 繁體中文（中國台灣） | `zh-Hant-TW` | `zh-Hant-TW, zh-Hans-CN, ja-JP, en-US` |
| 4 | 繁體中文（中國香港） | `zh-Hant-HK` | `zh-Hant-HK, zh-Hant-TW, zh-Hans-CN, en-US` |
| 5 | 繁體中文（中國澳門） | `zh-Hant-MO` | `zh-Hant-MO, zh-Hant-HK, zh-Hans-CN, en-US` |
| 6 | English | `en-US` | `en-US, ja-JP` |

回退顺序理由：

- 日/英沿用原厂 Kyocera LocalePicker 的 `[ja,en]` / `[en,ja]`。
- 简体中文：首选简体；若应用只有繁体资源，繁体比日文更易读，故第二回退
  `zh-Hant-TW`；随后是原厂日文资源与英文。
- 繁体（台/港/澳）：本地区 → 邻近繁体地区 → 简体中文（当前项目 105 个翻译包
  的主体是 `zh-rCN`，可作为繁体缺失时的中文回退）→ 英文。香港/澳门不写日文回退，
  以英文收尾（与任务给定的顺序一致）。
- 全部通过公开 API `LocaleList.forLanguageTags(...)` 构造，再经反射调用隐藏入口
  `com.android.internal.app.LocalePicker.updateLocales(LocaleList)`（与 v3 相同）。

## 2. 当前语言检测

`LocalePolicy.matchOption(Locale)`（纯 Java，可桌面 JVM 单测）按 **script 优先、
再 country** 区分中文地区：

1. `ja` → `ja-JP`；`en` → `en-US`。
2. `zh` 且显式 `Hant`：`HK` → `zh-Hant-HK`，`MO` → `zh-Hant-MO`，其它（TW/CN/SG/无地区）→ `zh-Hant-TW`。
3. `zh` 且显式 `Hans`：→ `zh-Hans-CN`（唯一的简体选项）。
4. `zh` 无显式 script：`TW`/`HK`/`MO` 分别映射三项繁体；`CN`/`SG`/`MY`/无地区 → `zh-Hans-CN`。
5. 非 ja/en/zh 返回 `null`，在 LocaleList 中跳过；全部不匹配时默认 `ja-JP`（原厂默认 locale）。

Activity 依次检查：本 Activity 的 `Configuration.getLocales()`（用户实际看到的）→
`LocaleList.getDefault()` → `Locale.getDefault()` → 默认 `ja-JP`。
当前项在列表右侧显示本地化标记：`選択中` / `当前` / `目前` / `Selected`。

## 3. 按键与界面

- 启动即给 `ListView` 焦点（无需触摸）；上下方向键移动，浅蓝底 + 蓝色边框（`#FFB3E5FC` + `#FF0288D1` 2dp）高亮当前焦点行。
- 决定/中心键：`DPAD_CENTER`、`ENTER`、`NUMPAD_ENTER`、`BUTTON_A`；ListView 自己处理
  时走 `onItemClick`，否则由 Activity `onKeyDown` 兜底（两条路径只触发一次）。
- 数字键 `1`–`6`（含小键盘 `NUMPAD_1`–`6`）直接切换；行首显示 1–6 序号。长按重复事件忽略。
- 返回键不做拦截，由系统 finish 回 NFP 语言页。
- 6 行紧凑布局：行高最小 58dp、名称 20sp、左右 12dp 内边距，适配 KYF42 的
  480×854 @ 240dpi（约 320dp 宽）；放不下时 `ListView` 可滚动（`fadeScrollbars=false`）。
- 切换成功立即更新标记并 Toast；等待 `onConfigurationChanged` 与 350ms 延迟刷新确认。
  切换失败 Toast 并写 `Log.e("Kyf42Locale", ...)`，不会崩溃。

## 4. 本地化文案

`res/values`（默认日文）、`values-en`、`values-zh-rCN`、`values-zh-rTW`、
`values-zh-rHK`、`values-zh-rMO`。原生选项名只在默认 `values/strings.xml`
以 `translatable="false"` 定义，包含精确中文全角名称；不随 UI 语言翻译。

| 资源 | ja | en | zh-CN | zh-TW / zh-HK / zh-MO |
|---|---|---|---|---|
| `title` | 言語 | Language | 语言 | 語言 |
| `selected` | 選択中 | Selected | 当前 | 目前 |
| `hint` | 上下キーで選択、決定キーで切り替え<br>数字キー 1〜6 で直接切り替え | Up/Down to select, Center to confirm<br>1–6 to switch directly | 上下键选择，确认键切换<br>数字键 1–6 直接切换 | 上下鍵選擇，確認鍵切換<br>數字鍵 1–6 直接切換 |
| `toast_changed` | 言語を切り替えました | Language changed | 语言已切换 | 語言已切換 |
| `toast_same` | 現在の言語です | Already selected | 已是当前语言 | 已是目前語言 |
| `toast_failed` | 言語を切り替えできませんでした | Could not change language | 语言切换失败 | 語言切換失敗 |

所有标题/提示/Toast 均无多余句号；繁体用字为台湾/香港/澳门通用书面语。原生名称：
`日本語`、`简体中文（中国大陆）`、`繁體中文（中國台灣）`、`繁體中文（中國香港）`、
`繁體中文（中國澳門）`、`English`。

## 5. 工程结构

| 路径 | 说明 |
|---|---|
| `AndroidManifest.xml` | 包名/组件/权限不变；`versionCode=2`、`versionName=2.0-v4`；`minSdk/targetSdk=29`；`usesNonSdkApi=true`；Activity exported、`configChanges=locale\|layoutDirection`、无 LAUNCHER、无 sharedUserId |
| `src/org/kyf42/locale/LocalePolicy.java` | 纯 Java：6 项顺序、fallback 矩阵、script/country 检测 |
| `src/org/kyf42/locale/LocalePickerActivity.java` | ListView UI、按键、当前项标记、反射调用 `LocalePicker.updateLocales` |
| `res/` | 布局/selector/主题/6 套字符串；默认 `values` 为日文 |
| `tests/org/kyf42/locale/LocalePolicyTest.java` | 桌面 JVM 单测：15 组 / 222 断言（顺序、fallback、地区检测、默认值） |
| `tools/verify_v4.py` | 静态校验 + JVM 单测 + aapt2 重链接 + 兼容性/可复现性检查，输出 `verification.json` 与 `evidence/` |

构建脚本在 [`source/tools/build_locale_picker_v4.py`](../../tools/build_locale_picker_v4.py)。

## 6. 构建与校验

```bash
cd /Users/vhenss/Downloads/kyf42_full3814kaihatsu/35Garaho-work
source env.sh
python3 scripts/build_locale_picker_v4.py            # 构建 + 校验
python3 scripts/build_locale_picker_v4.py --verify-only
```

产物：

- 主输出：`out/helpers/Kyf42LocalePicker.apk`（覆盖 v3；v3 归档仍在 `work/analysis/locale-picker-v3/build/`）
- v4 副本：`work/analysis/locale-picker-v4/build/Kyf42LocalePicker.apk`
- 中间产物/日志：`work/analysis/locale-picker-v4/build/`（`build-info.json`、`build.log`、`intermediate/`）
- 校验：`work/analysis/locale-picker-v4/verification.json`、`evidence/`

工具链与 v3 相同：`aapt2`/`javac`/`d8`/`zipalign`/`apksigner`（build-tools 36.0.0、
android-29 `android.jar`、Android Studio JBR），项目 keystore
`tools/keys/kyf42-overlay.jks`（alias `kyf42zh`，证书 SHA-256
`434f39f6af7af754607c44b18d23ce99aa2b758937f6779584dec363cfd58e5a`，**非平台签名**）。
签名配置 v1+v2、禁用 v3。zip 条目时间戳固定为 1980-01-01、签名时 `TZ=UTC`，
同一源码重复构建得到字节级相同的 APK（见 `evidence/reproducibility.txt`）。

## 7. 集成契约（保持不变）

- 包名 `org.kyf42.locale`、组件 `org.kyf42.locale.LocalePickerActivity` 不变；
  现有 `Kyf42ZhNfpLangEntry.apk` RRO 的 intent 目标无需改动。
- 权限仍只有 `CHANGE_CONFIGURATION` + `WRITE_SETTINGS`；不新增权限、无 sharedUserId、
  无 LAUNCHER、非平台签名。`out/helpers/privapp-permissions-kyf42-locale.xml`
  与 `out/helpers/hiddenapi-package-whitelist-kyf42-locale.xml` 无需改动。
- 仍安装到 `/product/priv-app/Kyf42LocalePicker/Kyf42LocalePicker.apk`；
  白名单 XML 必须与 APK 同镜像（`ro.control_privapp_permissions=enforce`）。
- **`report/helper-apps.json` 与 `report/locale-picker-integration.json` 不在本任务
  写入范围，仍记录 v3 的 sha256/大小**；Lead 合并时需要把 `locale-picker` 条目
  刷新为 v4 的 APK 指纹（见 `verification.json` 的 `details.artifacts.apk`）。

## 8. 实机验证要点与已知限制

1. `adb shell am start -n org.kyf42.locale/.LocalePickerActivity` 或 NFP → 语言和输入法 → Language 行。
2. 检查 6 行顺序、原生名称（含全角括号与“中国/中國”）、当前项标记、焦点高亮；用方向键/中心键/数字键 1–6/返回键逐项验证。
3. 每次切换后：
   ```bash
   adb shell settings get system system_locales
   adb shell getprop persist.sys.locale
   adb logcat -d -s Kyf42Locale
   ```
   期望 `system_locales` 与 §1 的 fallback 完全一致；`persist.sys.locale` 取决于
   框架可用的 locale 资源/翻译 RRO（见报告 §实机验证）。
4. 已知限制：繁体三项的界面语言依赖本 picker 自带 `values-zh-rTW/HK/MO`；
   其它应用是否显示繁体取决于其资源或 v4 繁体翻译 RRO；仅有 `zh-rCN` 的应用会按
   fallback 显示简体中文。原厂 NFP/framework 不被本工程修改。
5. 物理按键键值如与标准 Android KEYCODE 不一致，或隐藏 API 被 ROM 额外拦截，
   按 `report/locale-picker-v4.md` 的失败判定与回退处理。
