package org.kyf42.locale;

import android.app.Activity;
import android.content.pm.PackageManager;
import android.content.res.Configuration;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.os.LocaleList;
import android.util.Log;
import android.view.KeyEvent;
import android.view.View;
import android.view.ViewGroup;
import android.widget.AdapterView;
import android.widget.BaseAdapter;
import android.widget.ListView;
import android.widget.TextView;
import android.widget.Toast;

import java.lang.reflect.Method;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;

/**
 * KYF42 keypad-friendly system language picker (v4).
 *
 * <p>Reachable from the stock Kyocera Settings ("NFP") language page through
 * the existing RRO that retargets the {@code phone_language} preference to
 * this activity.  It shows six native-language entries in a focusable ListView:
 *
 * <pre>
 *   1  日本語
 *   2  简体中文（中国大陆）
 *   3  繁體中文（中國台灣）
 *   4  繁體中文（中國香港）
 *   5  繁體中文（中國澳門）
 *   6  English
 * </pre>
 *
 * <p>Keys: D-pad Up/Down moves the focus highlight; Center / OK / Enter
 * confirms the focused row; number keys 1-6 switch directly; Back exits.
 * The current language is detected by script and region (so zh-CN, zh-TW,
 * zh-HK and zh-MO are distinguished) and marked with a localized
 * "selected" label.
 *
 * <p>Selection is applied through the same framework entry point used by the
 * stock AOSP Settings LocaleListEditor and the stock Kyocera LocalePicker:
 * {@code com.android.internal.app.LocalePicker.updateLocales(LocaleList)}.
 * The hidden API is reached purely by reflection; there is no compile-time
 * reference to any hidden type.  NFP and framework are not modified.
 *
 * <p>Install/keep the v3 integration contract: privileged product app under
 * {@code /product/priv-app/Kyf42LocalePicker/}, unchanged package
 * {@code org.kyf42.locale}, unchanged activity class, exactly
 * {@code CHANGE_CONFIGURATION} + {@code WRITE_SETTINGS},
 * {@code android:usesNonSdkApi="true"}, no sharedUserId, no launcher entry.
 */
public class LocalePickerActivity extends Activity {
    private static final String TAG = "Kyf42Locale";

    /**
     * Native option names (translatable="false" string resources).  The order
     * MUST match {@link LocalePolicy#optionTags()}:
     * ja-JP, zh-Hans-CN, zh-Hant-TW, zh-Hant-HK, zh-Hant-MO, en-US.
     */
    private static final int[] LABEL_IDS = {
            R.string.locale_ja,
            R.string.locale_zh_cn,
            R.string.locale_zh_tw,
            R.string.locale_zh_hk,
            R.string.locale_zh_mo,
            R.string.locale_en,
    };

    private final List<Option> mOptions = new ArrayList<Option>();
    private final Handler mHandler = new Handler();
    private ListView mList;
    private TextView mHint;
    private LocaleAdapter mAdapter;
    private String mCurrentOption = LocalePolicy.DEFAULT_OPTION;

    private final Runnable mRefreshRunnable = new Runnable() {
        @Override
        public void run() {
            refreshUi();
        }
    };

    private static final class Option {
        final String tag;
        final String nativeLabel;

        Option(String tag, String nativeLabel) {
            this.tag = tag;
            this.nativeLabel = nativeLabel;
        }
    }

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        Log.i(TAG, "onCreate pkg=" + getPackageName()
                + " CHANGE_CONFIGURATION=" + permissionState("android.permission.CHANGE_CONFIGURATION")
                + " WRITE_SETTINGS=" + permissionState("android.permission.WRITE_SETTINGS")
                + " usesNonSdkApi(manifest)=true"
                + " sdk=" + Build.VERSION.SDK_INT
                + " options=" + LocalePolicy.optionTags().size());

        setContentView(R.layout.activity_locale_picker);
        mList = (ListView) findViewById(R.id.locale_list);
        mHint = (TextView) findViewById(R.id.locale_hint);

        List<String> tags = LocalePolicy.optionTags();
        if (tags.size() != LABEL_IDS.length) {
            throw new IllegalStateException("Option/label count mismatch: "
                    + tags.size() + " vs " + LABEL_IDS.length);
        }
        for (int i = 0; i < tags.size(); i++) {
            mOptions.add(new Option(tags.get(i), getString(LABEL_IDS[i])));
        }

        mAdapter = new LocaleAdapter();
        mList.setAdapter(mAdapter);
        mList.setChoiceMode(ListView.CHOICE_MODE_SINGLE);
        mList.setOnItemClickListener(new AdapterView.OnItemClickListener() {
            @Override
            public void onItemClick(AdapterView<?> parent, View view, int position, long id) {
                onOptionClicked(position);
            }
        });
        mList.setFocusable(true);
        mList.setFocusableInTouchMode(true);
        mList.setItemsCanFocus(false);
    }

    @Override
    protected void onResume() {
        super.onResume();
        refreshUi();
        // Give the ListView key focus so the hardware D-pad / center key works
        // immediately without touching the screen.
        mList.post(new Runnable() {
            @Override
            public void run() {
                mList.requestFocus();
            }
        });
    }

    @Override
    protected void onDestroy() {
        mHandler.removeCallbacks(mRefreshRunnable);
        super.onDestroy();
    }

    @Override
    public void onConfigurationChanged(Configuration newConfig) {
        super.onConfigurationChanged(newConfig);
        // The manifest handles locale|layoutDirection, so we stay alive and
        // refresh title/hint/marker after the framework applied the new
        // locale list.
        refreshUi();
        if (mList != null) {
            mList.requestFocus();
        }
    }

    @Override
    public void onWindowFocusChanged(boolean hasFocus) {
        super.onWindowFocusChanged(hasFocus);
        if (hasFocus && mList != null && !mList.hasFocus()) {
            mList.requestFocus();
        }
    }

    /**
     * Number keys 1-6 switch directly.  Confirm keys (D-pad center, Enter,
     * numpad Enter, button A) are handled here as a fallback for keypads whose
     * center key is not consumed by ListView itself; when ListView does consume
     * the key it triggers onItemClick instead (only one of the two paths runs).
     * Back is intentionally not intercepted so the system finishes the activity.
     */
    @Override
    public boolean onKeyDown(int keyCode, KeyEvent event) {
        int numberPosition = optionForNumberKey(keyCode);
        if (numberPosition >= 0 && numberPosition < mOptions.size()) {
            if (event.getRepeatCount() == 0) {
                onOptionClicked(numberPosition);
            }
            return true;
        }
        if (isConfirmKey(keyCode)) {
            if (event.getRepeatCount() == 0) {
                onOptionClicked(currentSelection());
            }
            return true;
        }
        return super.onKeyDown(keyCode, event);
    }

    private static boolean isConfirmKey(int keyCode) {
        return keyCode == KeyEvent.KEYCODE_DPAD_CENTER
                || keyCode == KeyEvent.KEYCODE_ENTER
                || keyCode == KeyEvent.KEYCODE_NUMPAD_ENTER
                || keyCode == KeyEvent.KEYCODE_BUTTON_A;
    }

    private static int optionForNumberKey(int keyCode) {
        switch (keyCode) {
            case KeyEvent.KEYCODE_1:
            case KeyEvent.KEYCODE_NUMPAD_1:
                return 0;
            case KeyEvent.KEYCODE_2:
            case KeyEvent.KEYCODE_NUMPAD_2:
                return 1;
            case KeyEvent.KEYCODE_3:
            case KeyEvent.KEYCODE_NUMPAD_3:
                return 2;
            case KeyEvent.KEYCODE_4:
            case KeyEvent.KEYCODE_NUMPAD_4:
                return 3;
            case KeyEvent.KEYCODE_5:
            case KeyEvent.KEYCODE_NUMPAD_5:
                return 4;
            case KeyEvent.KEYCODE_6:
            case KeyEvent.KEYCODE_NUMPAD_6:
                return 5;
            default:
                return -1;
        }
    }

    private int currentSelection() {
        int position = mList == null ? ListView.INVALID_POSITION : mList.getSelectedItemPosition();
        if (position < 0 || position >= mOptions.size()) {
            position = LocalePolicy.indexOfOption(mCurrentOption);
        }
        return position;
    }

    private String permissionState(String permission) {
        try {
            return checkSelfPermission(permission) == PackageManager.PERMISSION_GRANTED
                    ? "granted" : "denied";
        } catch (Throwable t) {
            return "error:" + t.getClass().getSimpleName();
        }
    }

    /**
     * Determine the current option.  The activity's own configuration (what
     * the user actually sees) wins, then the process LocaleList default, then
     * Locale.getDefault(); unsupported locales are skipped and ja-JP is the
     * final default.
     */
    private String detectCurrentOption() {
        String matched = matchLocales(getResources().getConfiguration().getLocales());
        if (matched == null) {
            matched = matchLocales(LocaleList.getDefault());
        }
        if (matched == null) {
            matched = LocalePolicy.matchOption(Locale.getDefault());
        }
        return matched != null ? matched : LocalePolicy.DEFAULT_OPTION;
    }

    private static String matchLocales(LocaleList locales) {
        if (locales == null) {
            return null;
        }
        for (int i = 0; i < locales.size(); i++) {
            String option = LocalePolicy.matchOption(locales.get(i));
            if (option != null) {
                return option;
            }
        }
        return null;
    }

    private void refreshUi() {
        mCurrentOption = detectCurrentOption();
        applyUi();
    }

    private void applyUi() {
        setTitle(R.string.title);
        if (mHint != null) {
            mHint.setText(R.string.hint);
        }
        if (mAdapter != null) {
            mAdapter.notifyDataSetChanged();
        }
        if (mList != null) {
            int index = LocalePolicy.indexOfOption(mCurrentOption);
            if (index >= 0) {
                mList.setItemChecked(index, true);
                mList.setSelection(index);
            }
            if (!mList.hasFocus()) {
                mList.requestFocus();
            }
        }
    }

    private void onOptionClicked(int position) {
        if (position < 0 || position >= mOptions.size()) {
            return;
        }
        Option option = mOptions.get(position);
        if (option.tag.equals(mCurrentOption)) {
            Toast.makeText(this, R.string.toast_same, Toast.LENGTH_SHORT).show();
            return;
        }

        LocaleList target = buildLocaleList(option.tag);
        if (applyLocale(target)) {
            Log.i(TAG, "Locale change requested: " + target.toLanguageTags()
                    + " option=" + option.tag);
            mCurrentOption = option.tag;
            Toast.makeText(this, R.string.toast_changed, Toast.LENGTH_SHORT).show();
            // Show the new marker/selection immediately; the framework
            // configuration change and the delayed refresh confirm it.
            applyUi();
            mHandler.removeCallbacks(mRefreshRunnable);
            mHandler.postDelayed(mRefreshRunnable, 350L);
        } else {
            Log.e(TAG, "Locale change FAILED for " + target.toLanguageTags()
                    + " option=" + option.tag);
            Toast.makeText(this, R.string.toast_failed, Toast.LENGTH_LONG).show();
        }
    }

    /**
     * Build the ordered LocaleList for an option.  The first entry is always
     * the chosen locale; the rest are the fallback chain from LocalePolicy.
     */
    private static LocaleList buildLocaleList(String optionTag) {
        if (!LocalePolicy.isSupportedOption(optionTag)) {
            throw new IllegalArgumentException("Unsupported locale option: " + optionTag);
        }
        return LocaleList.forLanguageTags(LocalePolicy.fallbackListFor(optionTag));
    }

    /**
     * Apply through com.android.internal.app.LocalePicker.updateLocales, the
     * exact entry point used by AOSP Settings' LocaleListEditor and by the
     * stock Kyocera LocalePicker.  LocalePicker is a hidden API; on this ROM
     * its method is on the "unsupported" list and this app additionally gets
     * HIDDEN_API_ENFORCEMENT_DISABLED via its system-app flag +
     * android:usesNonSdkApi="true".
     */
    private boolean applyLocale(LocaleList locales) {
        try {
            Class<?> localePicker = Class.forName("com.android.internal.app.LocalePicker");
            Method updateLocales = localePicker.getMethod("updateLocales", LocaleList.class);
            updateLocales.invoke(null, locales);
            return true;
        } catch (Throwable t) {
            Log.e(TAG, "LocalePicker.updateLocales failed", t);
            return false;
        }
    }

    private final class LocaleAdapter extends BaseAdapter {
        @Override
        public int getCount() {
            return mOptions.size();
        }

        @Override
        public Object getItem(int position) {
            return mOptions.get(position);
        }

        @Override
        public long getItemId(int position) {
            return position;
        }

        @Override
        public View getView(int position, View convertView, ViewGroup parent) {
            View row = convertView;
            if (row == null) {
                row = getLayoutInflater().inflate(R.layout.locale_item, parent, false);
            }
            Option option = mOptions.get(position);
            TextView index = (TextView) row.findViewById(R.id.locale_index);
            TextView name = (TextView) row.findViewById(R.id.locale_name);
            TextView selected = (TextView) row.findViewById(R.id.locale_selected);

            index.setText(String.valueOf(position + 1));
            name.setText(option.nativeLabel);
            // Ask the text renderer for the item's own locale so Chinese
            // glyphs use the matching Simplified/Traditional font variant.
            name.setTextLocale(Locale.forLanguageTag(option.tag));

            boolean isCurrent = option.tag.equals(mCurrentOption);
            selected.setText(R.string.selected);
            selected.setVisibility(isCurrent ? View.VISIBLE : View.INVISIBLE);
            // The marker uses the UI language, but keeping its text locale
            // explicit avoids a stale locale during the config transition.
            LocaleList uiLocales = getResources().getConfiguration().getLocales();
            if (!uiLocales.isEmpty()) {
                selected.setTextLocale(uiLocales.get(0));
            }
            return row;
        }
    }
}
