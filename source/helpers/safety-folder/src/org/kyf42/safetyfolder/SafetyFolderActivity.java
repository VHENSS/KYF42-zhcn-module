package org.kyf42.safetyfolder;

import android.app.Activity;
import android.content.ActivityNotFoundException;
import android.content.ComponentName;
import android.content.Intent;
import android.content.pm.ActivityInfo;
import android.content.pm.PackageManager;
import android.graphics.drawable.Drawable;
import android.os.Bundle;
import android.view.KeyEvent;
import android.view.LayoutInflater;
import android.view.View;
import android.view.ViewGroup;
import android.widget.AdapterView;
import android.widget.BaseAdapter;
import android.widget.ImageView;
import android.widget.ListView;
import android.widget.TextView;
import android.widget.Toast;

/**
 * Minimal two-item "Security" folder used as the target of AfpHome's
 * level2_list.xml safety entry.  The stock AfpSecondLauncher.SafetyActivity
 * hard-codes seven entries (including au services the user asked us to remove
 * from this folder); this helper keeps only the two required entries:
 *
 *   1. 災害対策機能 / 灾害预警  -> AfpSecondLauncher.DisasterActivity
 *   2. データお預かり / 数据备份与恢复 -> Mamoru LaunchActivity
 *
 * Keypad: DPAD up/down + center/OK via ListView; numeric 1/2 directly launch
 * the first/second entry (matching the stock folder's tenkey behaviour).
 */
public class SafetyFolderActivity extends Activity {
    private static final String DISASTER_PKG = "jp.kyocera.afp2ndlauncher";
    private static final String DISASTER_CLS = "jp.kyocera.afp2ndlauncher.activity.DisasterActivity";
    private static final String BACKUP_PKG = "com.kddi.android.mamoru";
    private static final String BACKUP_CLS = "com.kddi.android.mamoru.activities.LaunchActivity";

    private final Entry[] entries = new Entry[2];
    private ListView listView;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_safety_folder);
        entries[0] = new Entry(getString(R.string.item_disaster), DISASTER_PKG, DISASTER_CLS);
        entries[1] = new Entry(getString(R.string.item_backup), BACKUP_PKG, BACKUP_CLS);
        listView = (ListView) findViewById(R.id.folder_list);
        listView.setAdapter(new FolderAdapter());
        listView.setOnItemClickListener(new AdapterView.OnItemClickListener() {
            @Override
            public void onItemClick(AdapterView<?> parent, View view, int position, long id) {
                launch(position);
            }
        });
        listView.requestFocus();
    }

    @Override
    public boolean onKeyDown(int keyCode, KeyEvent event) {
        if (event.getRepeatCount() == 0) {
            if (keyCode == KeyEvent.KEYCODE_1 || keyCode == KeyEvent.KEYCODE_NUMPAD_1) {
                launch(0);
                return true;
            }
            if (keyCode == KeyEvent.KEYCODE_2 || keyCode == KeyEvent.KEYCODE_NUMPAD_2) {
                launch(1);
                return true;
            }
        }
        return super.onKeyDown(keyCode, event);
    }

    private void launch(int index) {
        if (index < 0 || index >= entries.length) {
            return;
        }
        Entry entry = entries[index];
        Intent intent = new Intent(Intent.ACTION_MAIN);
        intent.setComponent(new ComponentName(entry.packageName, entry.className));
        try {
            startActivity(intent);
        } catch (ActivityNotFoundException e) {
            Toast.makeText(this, R.string.app_not_found, Toast.LENGTH_SHORT).show();
        } catch (SecurityException e) {
            Toast.makeText(this, R.string.app_not_found, Toast.LENGTH_SHORT).show();
        }
    }

    private Drawable loadIcon(Entry entry) {
        PackageManager pm = getPackageManager();
        try {
            ActivityInfo info = pm.getActivityInfo(
                    new ComponentName(entry.packageName, entry.className), 0);
            Drawable icon = info.loadIcon(pm);
            if (icon != null) {
                return icon;
            }
        } catch (Exception ignored) {
            // fall through to package icon/fallback
        }
        try {
            return pm.getApplicationIcon(entry.packageName);
        } catch (Exception ignored) {
            return getResources().getDrawable(android.R.drawable.ic_menu_manage, getTheme());
        }
    }

    private static final class Entry {
        final String label;
        final String packageName;
        final String className;
        Drawable icon;
        boolean iconLoaded;

        Entry(String label, String packageName, String className) {
            this.label = label;
            this.packageName = packageName;
            this.className = className;
        }
    }

    private final class FolderAdapter extends BaseAdapter {
        private final LayoutInflater inflater = LayoutInflater.from(SafetyFolderActivity.this);

        @Override
        public int getCount() {
            return entries.length;
        }

        @Override
        public Object getItem(int position) {
            return entries[position];
        }

        @Override
        public long getItemId(int position) {
            return position;
        }

        @Override
        public View getView(int position, View convertView, ViewGroup parent) {
            View view = convertView;
            if (view == null) {
                view = inflater.inflate(R.layout.item_safety_folder, parent, false);
            }
            Entry entry = entries[position];
            ImageView iconView = (ImageView) view.findViewById(R.id.item_icon);
            TextView labelView = (TextView) view.findViewById(R.id.item_label);
            if (!entry.iconLoaded) {
                entry.icon = loadIcon(entry);
                entry.iconLoaded = true;
            }
            iconView.setImageDrawable(entry.icon);
            labelView.setText(entry.label);
            return view;
        }
    }
}
