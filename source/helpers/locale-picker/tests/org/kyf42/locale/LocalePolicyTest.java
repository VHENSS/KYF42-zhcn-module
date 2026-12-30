package org.kyf42.locale;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.List;
import java.util.Locale;

/**
 * Desktop-JVM unit test for the pure-Java locale policy.  No Android runtime is
 * needed: locale tags are parsed with java.util.Locale, the same parser the
 * Android framework exposes through android.os.LocaleList.
 */
public final class LocalePolicyTest {
    private static final List<String> FAILURES = new ArrayList<String>();
    private static int sTests;
    private static int sAssertions;

    private static final String JA = "ja-JP";
    private static final String ZH_CN = "zh-Hans-CN";
    private static final String ZH_TW = "zh-Hant-TW";
    private static final String ZH_HK = "zh-Hant-HK";
    private static final String ZH_MO = "zh-Hant-MO";
    private static final String EN = "en-US";

    @SuppressWarnings("deprecation")
    public static void main(String[] args) {
        runTest("option_order_is_exact", new Runnable() {
            @Override
            public void run() {
                assertEquals("option count", 6, LocalePolicy.optionTags().size());
                assertEquals("option order",
                        Arrays.asList(JA, ZH_CN, ZH_TW, ZH_HK, ZH_MO, EN),
                        LocalePolicy.optionTags());
                assertEquals("default option", JA, LocalePolicy.DEFAULT_OPTION);
            }
        });

        runTest("fallback_lists_are_exact", new Runnable() {
            @Override
            public void run() {
                assertFallback(JA, JA, EN);
                assertFallback(ZH_CN, ZH_CN, ZH_TW, JA, EN);
                assertFallback(ZH_TW, ZH_TW, ZH_CN, JA, EN);
                assertFallback(ZH_HK, ZH_HK, ZH_TW, ZH_CN, EN);
                assertFallback(ZH_MO, ZH_MO, ZH_HK, ZH_CN, EN);
                assertFallback(EN, EN, JA);
            }
        });

        runTest("fallback_lists_invariants", new Runnable() {
            @Override
            public void run() {
                for (String option : LocalePolicy.optionTags()) {
                    String[] tags = LocalePolicy.fallbackTags(option);
                    assertEquals("first fallback is option (" + option + ")", option, tags[0]);
                    assertEquals("no duplicate fallback (" + option + ")",
                            tags.length, new java.util.LinkedHashSet<String>(Arrays.asList(tags)).size());
                    for (String tag : tags) {
                        assertEquals("fallback supported (" + tag + ")", true,
                                LocalePolicy.isSupportedOption(tag));
                        assertEquals("fallback tag canonical (" + tag + ")", tag,
                                Locale.forLanguageTag(tag).toLanguageTag());
                        assertEquals("fallback matches itself (" + tag + ")", tag,
                                LocalePolicy.matchOption(Locale.forLanguageTag(tag)));
                    }
                    assertEquals("fallbackListFor matches tags (" + option + ")",
                            join(tags), LocalePolicy.fallbackListFor(option));
                    assertEquals("fallbackListFor has no spaces (" + option + ")", false,
                            LocalePolicy.fallbackListFor(option).contains(" "));
                }
            }
        });

        runTest("match_japanese", new Runnable() {
            @Override
            public void run() {
                assertEquals("ja-JP", JA, LocalePolicy.matchOption(Locale.forLanguageTag("ja-JP")));
                assertEquals("ja", JA, LocalePolicy.matchOption(Locale.forLanguageTag("ja")));
                assertEquals("new Locale(ja, JP)", JA,
                        LocalePolicy.matchOption(new Locale("ja", "JP")));
                assertEquals("ja-JP-u-ca-japanese", JA,
                        LocalePolicy.matchOption(Locale.forLanguageTag("ja-JP-u-ca-japanese")));
            }
        });

        runTest("match_english", new Runnable() {
            @Override
            public void run() {
                assertEquals("en-US", EN, LocalePolicy.matchOption(Locale.forLanguageTag("en-US")));
                assertEquals("en", EN, LocalePolicy.matchOption(Locale.forLanguageTag("en")));
                assertEquals("en-GB", EN, LocalePolicy.matchOption(Locale.forLanguageTag("en-GB")));
                assertEquals("en-AU", EN, LocalePolicy.matchOption(Locale.forLanguageTag("en-AU")));
                assertEquals("new Locale(en, US)", EN,
                        LocalePolicy.matchOption(new Locale("en", "US")));
            }
        });

        runTest("match_simplified_chinese", new Runnable() {
            @Override
            public void run() {
                assertEquals("zh-Hans-CN", ZH_CN,
                        LocalePolicy.matchOption(Locale.forLanguageTag("zh-Hans-CN")));
                assertEquals("zh-CN", ZH_CN, LocalePolicy.matchOption(Locale.forLanguageTag("zh-CN")));
                assertEquals("zh-SG", ZH_CN, LocalePolicy.matchOption(Locale.forLanguageTag("zh-SG")));
                assertEquals("zh-MY", ZH_CN, LocalePolicy.matchOption(Locale.forLanguageTag("zh-MY")));
                assertEquals("zh", ZH_CN, LocalePolicy.matchOption(Locale.forLanguageTag("zh")));
                assertEquals("zh-Hans", ZH_CN,
                        LocalePolicy.matchOption(Locale.forLanguageTag("zh-Hans")));
                assertEquals("zh-Hans-SG", ZH_CN,
                        LocalePolicy.matchOption(Locale.forLanguageTag("zh-Hans-SG")));
                // Explicit script wins over region: Hans has only the CN option.
                assertEquals("zh-Hans-TW -> CN", ZH_CN,
                        LocalePolicy.matchOption(Locale.forLanguageTag("zh-Hans-TW")));
                assertEquals("zh-Hans-HK -> CN", ZH_CN,
                        LocalePolicy.matchOption(Locale.forLanguageTag("zh-Hans-HK")));
                assertEquals("new Locale(zh, CN)", ZH_CN,
                        LocalePolicy.matchOption(new Locale("zh", "CN")));
            }
        });

        runTest("match_traditional_chinese_taiwan", new Runnable() {
            @Override
            public void run() {
                assertEquals("zh-Hant-TW", ZH_TW,
                        LocalePolicy.matchOption(Locale.forLanguageTag("zh-Hant-TW")));
                assertEquals("zh-TW", ZH_TW, LocalePolicy.matchOption(Locale.forLanguageTag("zh-TW")));
                assertEquals("zh-Hant", ZH_TW,
                        LocalePolicy.matchOption(Locale.forLanguageTag("zh-Hant")));
                assertEquals("zh-Hant-CN -> TW", ZH_TW,
                        LocalePolicy.matchOption(Locale.forLanguageTag("zh-Hant-CN")));
                assertEquals("zh-Hant-SG -> TW", ZH_TW,
                        LocalePolicy.matchOption(Locale.forLanguageTag("zh-Hant-SG")));
                assertEquals("new Locale(zh, TW)", ZH_TW,
                        LocalePolicy.matchOption(new Locale("zh", "TW")));
            }
        });

        runTest("match_traditional_chinese_hong_kong", new Runnable() {
            @Override
            public void run() {
                assertEquals("zh-Hant-HK", ZH_HK,
                        LocalePolicy.matchOption(Locale.forLanguageTag("zh-Hant-HK")));
                assertEquals("zh-HK", ZH_HK, LocalePolicy.matchOption(Locale.forLanguageTag("zh-HK")));
                assertEquals("builder Hant HK", ZH_HK,
                        LocalePolicy.matchOption(new Locale.Builder()
                                .setLanguage("zh").setScript("Hant").setRegion("HK").build()));
                assertEquals("new Locale(zh, HK)", ZH_HK,
                        LocalePolicy.matchOption(new Locale("zh", "HK")));
            }
        });

        runTest("match_traditional_chinese_macau", new Runnable() {
            @Override
            public void run() {
                assertEquals("zh-Hant-MO", ZH_MO,
                        LocalePolicy.matchOption(Locale.forLanguageTag("zh-Hant-MO")));
                assertEquals("zh-MO", ZH_MO, LocalePolicy.matchOption(Locale.forLanguageTag("zh-MO")));
                assertEquals("builder Hant MO", ZH_MO,
                        LocalePolicy.matchOption(new Locale.Builder()
                                .setLanguage("zh").setScript("Hant").setRegion("MO").build()));
                assertEquals("new Locale(zh, MO)", ZH_MO,
                        LocalePolicy.matchOption(new Locale("zh", "MO")));
            }
        });

        runTest("match_unsupported_locales", new Runnable() {
            @Override
            public void run() {
                assertEquals("fr-FR", null, LocalePolicy.matchOption(Locale.forLanguageTag("fr-FR")));
                assertEquals("de-DE", null, LocalePolicy.matchOption(Locale.forLanguageTag("de-DE")));
                assertEquals("ko-KR", null, LocalePolicy.matchOption(Locale.forLanguageTag("ko-KR")));
                assertEquals("root", null, LocalePolicy.matchOption(Locale.forLanguageTag("")));
                assertEquals("null", null, LocalePolicy.matchOption(null));
            }
        });

        runTest("detect_each_option_primary", new Runnable() {
            @Override
            public void run() {
                for (String option : LocalePolicy.optionTags()) {
                    Locale primary = Locale.forLanguageTag(option);
                    assertEquals("single " + option, option,
                            LocalePolicy.detectOption(Collections.singletonList(primary)));
                    assertEquals("primary wins " + option, option,
                            LocalePolicy.detectOption(Arrays.asList(primary,
                                    Locale.forLanguageTag(EN))));
                    assertEquals("varargs " + option, option,
                            LocalePolicy.detectOption(primary));
                }
            }
        });

        runTest("detect_distinguishes_chinese_regions", new Runnable() {
            @Override
            public void run() {
                assertEquals("TW before HK/CN", ZH_TW, LocalePolicy.detectOption(
                        Locale.forLanguageTag("zh-Hant-TW"),
                        Locale.forLanguageTag("zh-Hant-HK"),
                        Locale.forLanguageTag("zh-Hans-CN"),
                        Locale.forLanguageTag(EN)));
                assertEquals("HK before TW/CN", ZH_HK, LocalePolicy.detectOption(
                        Locale.forLanguageTag("zh-Hant-HK"),
                        Locale.forLanguageTag("zh-Hant-TW"),
                        Locale.forLanguageTag("zh-Hans-CN")));
                assertEquals("MO before HK/TW", ZH_MO, LocalePolicy.detectOption(
                        Locale.forLanguageTag("zh-Hant-MO"),
                        Locale.forLanguageTag("zh-Hant-HK"),
                        Locale.forLanguageTag("zh-Hant-TW")));
                assertEquals("CN before TW", ZH_CN, LocalePolicy.detectOption(
                        Locale.forLanguageTag("zh-Hans-CN"),
                        Locale.forLanguageTag("zh-Hant-TW")));
                assertEquals("legacy zh-TW", ZH_TW, LocalePolicy.detectOption(
                        Locale.forLanguageTag("zh-TW"), Locale.forLanguageTag("zh-CN")));
                assertEquals("legacy zh-HK", ZH_HK, LocalePolicy.detectOption(
                        Locale.forLanguageTag("zh-HK"), Locale.forLanguageTag("zh-CN")));
                assertEquals("legacy zh-MO", ZH_MO, LocalePolicy.detectOption(
                        Locale.forLanguageTag("zh-MO"), Locale.forLanguageTag("zh-CN")));
                assertEquals("bare zh -> CN", ZH_CN, LocalePolicy.detectOption(
                        Locale.forLanguageTag("zh"), Locale.forLanguageTag(EN)));
                assertEquals("Hant -> TW (after fr)", ZH_TW, LocalePolicy.detectOption(
                        Locale.forLanguageTag("fr-FR"), Locale.forLanguageTag("zh-Hant")));
                assertEquals("Hans -> CN (after fr)", ZH_CN, LocalePolicy.detectOption(
                        Locale.forLanguageTag("fr-FR"), Locale.forLanguageTag("zh-Hans")));
                assertEquals("Hant-CN -> TW (after fr)", ZH_TW, LocalePolicy.detectOption(
                        Locale.forLanguageTag("fr-FR"), Locale.forLanguageTag("zh-Hant-CN")));
            }
        });

        runTest("detect_skips_unsupported_and_defaults", new Runnable() {
            @Override
            public void run() {
                assertEquals("skip fr -> HK", ZH_HK, LocalePolicy.detectOption(
                        Locale.forLanguageTag("fr-FR"),
                        Locale.forLanguageTag("zh-Hant-HK"),
                        Locale.forLanguageTag(EN)));
                assertEquals("skip de/fr -> EN", EN, LocalePolicy.detectOption(
                        Locale.forLanguageTag("de-DE"),
                        Locale.forLanguageTag("fr-FR"),
                        Locale.forLanguageTag("en-GB")));
                assertEquals("only fr -> default ja", JA, LocalePolicy.detectOption(
                        Collections.singletonList(Locale.forLanguageTag("fr-FR"))));
                assertEquals("empty -> default ja", JA,
                        LocalePolicy.detectOption(Collections.<Locale>emptyList()));
                assertEquals("null list -> default ja", JA,
                        LocalePolicy.detectOption((List<Locale>) null));
                assertEquals("null varargs -> default ja", JA,
                        LocalePolicy.detectOption((Locale[]) null));
                assertEquals("en before ja", EN, LocalePolicy.detectOption(
                        Locale.forLanguageTag("en-US"), Locale.forLanguageTag("ja-JP")));
                assertEquals("ja before en", JA, LocalePolicy.detectOption(
                        Locale.forLanguageTag("ja-JP"), Locale.forLanguageTag("en-US")));
            }
        });

        runTest("lookup_and_mutation_safety", new Runnable() {
            @Override
            public void run() {
                for (int i = 0; i < LocalePolicy.optionTags().size(); i++) {
                    String tag = LocalePolicy.optionTags().get(i);
                    assertEquals("index of " + tag, i, LocalePolicy.indexOfOption(tag));
                    assertEquals("supported " + tag, true, LocalePolicy.isSupportedOption(tag));
                }
                assertEquals("unknown index", -1, LocalePolicy.indexOfOption("zh-Hant-CN"));
                assertEquals("null index", -1, LocalePolicy.indexOfOption(null));
                assertEquals("unknown supported", false, LocalePolicy.isSupportedOption("fr-FR"));

                String[] copy = LocalePolicy.fallbackTags(ZH_HK);
                copy[0] = "xx-XX";
                assertEquals("fallbackTags returns a copy", ZH_HK,
                        LocalePolicy.fallbackTags(ZH_HK)[0]);

                boolean threw = false;
                try {
                    LocalePolicy.fallbackTags("fr-FR");
                } catch (IllegalArgumentException expected) {
                    threw = true;
                }
                assertEquals("unsupported fallback throws", true, threw);
                boolean threwList = false;
                try {
                    LocalePolicy.fallbackListFor("zh-Hant-CN");
                } catch (IllegalArgumentException expected) {
                    threwList = true;
                }
                assertEquals("unsupported fallbackListFor throws", true, threwList);
            }
        });

        runTest("chinese_region_matrix", new Runnable() {
            @Override
            public void run() {
                // Every combination of the six option tags as primary + each
                // other option tag as fallback must keep the primary option.
                List<String> options = LocalePolicy.optionTags();
                for (String primary : options) {
                    for (String fallback : options) {
                        assertEquals("primary " + primary + " over " + fallback, primary,
                                LocalePolicy.detectOption(
                                        Locale.forLanguageTag(primary),
                                        Locale.forLanguageTag(fallback)));
                    }
                }
            }
        });

        System.out.println("JVM_TEST_SUMMARY {\"tests\":" + sTests
                + ",\"assertions\":" + sAssertions
                + ",\"failures\":" + FAILURES.size() + "}");
        if (!FAILURES.isEmpty()) {
            System.out.println("FAILURES:");
            for (String failure : FAILURES) {
                System.out.println("  - " + failure);
            }
        }
        System.exit(FAILURES.isEmpty() ? 0 : 1);
    }

    private static void runTest(String name, Runnable test) {
        sTests++;
        int before = FAILURES.size();
        try {
            test.run();
        } catch (Throwable t) {
            FAILURES.add(name + ": threw " + t);
        }
        if (FAILURES.size() == before) {
            System.out.println("PASS " + name);
        } else {
            System.out.println("FAIL " + name);
        }
    }

    private static void assertEquals(String what, Object expected, Object actual) {
        sAssertions++;
        boolean ok = expected == null ? actual == null : expected.equals(actual);
        if (!ok) {
            FAILURES.add(what + ": expected [" + expected + "] but was [" + actual + "]");
        }
    }

    private static void assertFallback(String option, String... expected) {
        assertEquals("fallback tags " + option, Arrays.asList(expected),
                Arrays.asList(LocalePolicy.fallbackTags(option)));
    }

    private static String join(String[] values) {
        StringBuilder builder = new StringBuilder();
        for (int i = 0; i < values.length; i++) {
            if (i > 0) {
                builder.append(',');
            }
            builder.append(values[i]);
        }
        return builder.toString();
    }
}
