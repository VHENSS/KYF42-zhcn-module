package org.kyf42.locale;

import java.util.Arrays;
import java.util.Collections;
import java.util.List;
import java.util.Locale;

/**
 * Pure-Java locale policy for the KYF42 keypad language picker (v4).
 *
 * <p>This class intentionally has no Android dependencies so the exact option
 * order, LocaleList fallback matrix and current-language matching rules can be
 * unit-tested on a desktop JVM ({@code tests/org/kyf42/locale/LocalePolicyTest.java}).
 * {@link LocalePickerActivity} converts the tag lists to an
 * {@code android.os.LocaleList} with {@code LocaleList.forLanguageTags(...)}.
 *
 * <p>Fallback rationale:
 * <ul>
 *   <li><b>ja-JP</b>: {@code [ja-JP, en-US]} — same as the stock Kyocera
 *       LocalePicker.</li>
 *   <li><b>en-US</b>: {@code [en-US, ja-JP]} — same as the stock picker.</li>
 *   <li><b>zh-Hans-CN</b>: {@code [zh-Hans-CN, zh-Hant-TW, ja-JP, en-US]} —
 *       keep Chinese first (Traditional Chinese is more readable to a Chinese
 *       user than Japanese when an app only ships zh-TW), then the stock
 *       Japanese resources, then English.</li>
 *   <li><b>zh-Hant-TW</b>: {@code [zh-Hant-TW, zh-Hans-CN, ja-JP, en-US]} —
 *       Traditional first, then Simplified Chinese resources (the bulk of the
 *       project's RRO translations), then Japanese/English for untranslated
 *       stock apps.</li>
 *   <li><b>zh-Hant-HK</b>: {@code [zh-Hant-HK, zh-Hant-TW, zh-Hans-CN, en-US]}
 *       — Hong Kong Traditional, then Taiwan Traditional (closest glyph /
 *       vocabulary fallback), then Simplified Chinese, then English.</li>
 *   <li><b>zh-Hant-MO</b>: {@code [zh-Hant-MO, zh-Hant-HK, zh-Hans-CN, en-US]}
 *       — Macau Traditional, then Hong Kong (closest regional variant), then
 *       Simplified Chinese, then English.</li>
 * </ul>
 *
 * <p>Current-language matching rules for Chinese (script first, then region):
 * <ul>
 *   <li>explicit script {@code Hant}: HK / MO keep their region; TW and every
 *       other region (or no region) map to zh-Hant-TW;</li>
 *   <li>explicit script {@code Hans}: map to zh-Hans-CN (the only Simplified
 *       option);</li>
 *   <li>no explicit script: country TW / HK / MO map to the matching
 *       Traditional option; CN / SG / MY / unknown map to zh-Hans-CN;</li>
 *   <li>a bare {@code zh} therefore defaults to zh-Hans-CN, and a bare
 *       {@code Hant} tag defaults to zh-Hant-TW.  Unsupported primary locales
 *       are skipped; if nothing matches the picker falls back to ja-JP, the
 *       stock device locale.</li>
 * </ul>
 */
final class LocalePolicy {
    static final String OPTION_JA = "ja-JP";
    static final String OPTION_ZH_CN = "zh-Hans-CN";
    static final String OPTION_ZH_TW = "zh-Hant-TW";
    static final String OPTION_ZH_HK = "zh-Hant-HK";
    static final String OPTION_ZH_MO = "zh-Hant-MO";
    static final String OPTION_EN = "en-US";

    /** Default when none of the current locales is supported (stock ja-JP). */
    static final String DEFAULT_OPTION = OPTION_JA;

    /** Menu order shown to the user; must match the label order in the Activity. */
    private static final String[] OPTIONS = {
            OPTION_JA,
            OPTION_ZH_CN,
            OPTION_ZH_TW,
            OPTION_ZH_HK,
            OPTION_ZH_MO,
            OPTION_EN,
    };

    /** Fallback LocaleList for each option; index 0 is always the option itself. */
    private static final String[][] FALLBACKS = {
            {OPTION_JA, OPTION_EN},
            {OPTION_ZH_CN, OPTION_ZH_TW, OPTION_JA, OPTION_EN},
            {OPTION_ZH_TW, OPTION_ZH_CN, OPTION_JA, OPTION_EN},
            {OPTION_ZH_HK, OPTION_ZH_TW, OPTION_ZH_CN, OPTION_EN},
            {OPTION_ZH_MO, OPTION_ZH_HK, OPTION_ZH_CN, OPTION_EN},
            {OPTION_EN, OPTION_JA},
    };

    private static final List<String> OPTION_LIST =
            Collections.unmodifiableList(Arrays.asList(OPTIONS));

    private LocalePolicy() {
    }

    /** Ordered option locale tags (immutable). */
    static List<String> optionTags() {
        return OPTION_LIST;
    }

    static int indexOfOption(String optionTag) {
        if (optionTag == null) {
            return -1;
        }
        for (int i = 0; i < OPTIONS.length; i++) {
            if (OPTIONS[i].equals(optionTag)) {
                return i;
            }
        }
        return -1;
    }

    static boolean isSupportedOption(String optionTag) {
        return indexOfOption(optionTag) >= 0;
    }

    /** Fallback tags for one option, as a defensive copy. */
    static String[] fallbackTags(String optionTag) {
        int index = indexOfOption(optionTag);
        if (index < 0) {
            throw new IllegalArgumentException("Unsupported option: " + optionTag);
        }
        return FALLBACKS[index].clone();
    }

    /** Fallback tags joined for {@code LocaleList.forLanguageTags(...)}. */
    static String fallbackListFor(String optionTag) {
        String[] tags = fallbackTags(optionTag);
        StringBuilder builder = new StringBuilder();
        for (int i = 0; i < tags.length; i++) {
            if (i > 0) {
                builder.append(',');
            }
            builder.append(tags[i]);
        }
        return builder.toString();
    }

    /**
     * Map one framework Locale to one of the six options, or {@code null} when
     * the language is not supported by the picker.
     */
    static String matchOption(Locale locale) {
        if (locale == null) {
            return null;
        }
        String language = locale.getLanguage();
        if ("ja".equals(language)) {
            return OPTION_JA;
        }
        if ("en".equals(language)) {
            return OPTION_EN;
        }
        if (!"zh".equals(language)) {
            return null;
        }
        String script = locale.getScript();
        String country = locale.getCountry();
        if ("Hant".equalsIgnoreCase(script)) {
            // Traditional script: honour HK / MO, anything else (TW, CN, SG,
            // unknown) uses the Taiwan option.
            if ("HK".equalsIgnoreCase(country)) {
                return OPTION_ZH_HK;
            }
            if ("MO".equalsIgnoreCase(country)) {
                return OPTION_ZH_MO;
            }
            return OPTION_ZH_TW;
        }
        if ("Hans".equalsIgnoreCase(script)) {
            // Simplified script: the mainland option is the only Hans choice.
            return OPTION_ZH_CN;
        }
        // Legacy language-region tags carry no script (zh-TW, zh-HK, zh-MO,
        // zh-CN, zh-SG, zh, ...): derive the option from the region.
        if ("TW".equalsIgnoreCase(country)) {
            return OPTION_ZH_TW;
        }
        if ("HK".equalsIgnoreCase(country)) {
            return OPTION_ZH_HK;
        }
        if ("MO".equalsIgnoreCase(country)) {
            return OPTION_ZH_MO;
        }
        return OPTION_ZH_CN;
    }

    /**
     * First supported option in the given locale preference list; falls back
     * to {@link #DEFAULT_OPTION} (ja-JP) when nothing matches.
     */
    static String detectOption(List<Locale> locales) {
        if (locales != null) {
            for (Locale locale : locales) {
                String option = matchOption(locale);
                if (option != null) {
                    return option;
                }
            }
        }
        return DEFAULT_OPTION;
    }

    static String detectOption(Locale... locales) {
        if (locales == null) {
            return DEFAULT_OPTION;
        }
        return detectOption(Arrays.asList(locales));
    }
}
