"""Clean links: the Java behaviour and the smali hook that makes it reachable."""
import pathlib, shutil, subprocess, tempfile, unittest
from tiktokmi import dexpatch
ROOT = pathlib.Path(__file__).resolve().parents[1]

STUBS = {
    'android/content/Context.java': '''package android.content;
public class Context {
 public static final int MODE_PRIVATE=0;
 private final SharedPreferences prefs=new SharedPreferences();
 public SharedPreferences getSharedPreferences(String name,int mode){return prefs;}
}''',
    'android/content/SharedPreferences.java': '''package android.content;
public class SharedPreferences {
 public boolean value=true;
 public boolean getBoolean(String key,boolean fallback){return value;}
 public Editor edit(){return new Editor(this);}
 public static class Editor{private final SharedPreferences p;Editor(SharedPreferences p){this.p=p;}
  public Editor putBoolean(String key,boolean v){p.value=v;return this;}public void apply(){}}
}''',
    'android/content/ClipData.java': '''package android.content;
public class ClipData {
 public String text;
 public static ClipData newPlainText(CharSequence label,CharSequence text){ClipData c=new ClipData();c.text=text.toString();return c;}
 public int getItemCount(){return 1;}
 public Item getItemAt(int i){return new Item(text);}
 public Description getDescription(){return new Description();}
 public static class Item{private final String text;Item(String text){this.text=text;}public CharSequence getText(){return text;}}
 public static class Description{public CharSequence getLabel(){return "";}}
}''',
    'android/content/ClipboardManager.java': '''package android.content;
public class ClipboardManager {public ClipData clip;public void setPrimaryClip(ClipData c){clip=c;}}''',
    'android/os/Looper.java': 'package android.os;public class Looper{public static Looper getMainLooper(){return new Looper();}}',
    'android/os/Handler.java': '''package android.os;
public class Handler{public Handler(Looper l){}public boolean post(Runnable r){r.run();return true;}}''',
    'mi/tiktokmi/Margy.java': '''package mi.tiktokmi;
import android.content.Context;
public final class Margy{public static final String PREFS="tiktokmi";private static final Context C=new Context();public static Context context(){return C;}}''',
    'mi/tiktokmi/Net.java': 'package mi.tiktokmi;public final class Net{public static void away(String what,Runnable work){work.run();}}',
    'mi/tiktokmi/Diary.java': 'package mi.tiktokmi;public final class Diary{public static void note(String line){}}',
    'mi/tiktokmi/Test.java': '''package mi.tiktokmi;
import android.content.*;
public class Test{
 static void check(boolean ok,String why){if(!ok)throw new AssertionError(why);}
 public static void main(String[] args){
  check("https://www.tiktok.com/@a/video/123".equals(ShareLinks.strip("https://www.tiktok.com/@a/video/123?_r=abc&u_code=x#z")),"query and fragment removed");
  check("https://www.tiktok.com/@_/video/42".equals(ShareLinks.strip("https://m.tiktok.com/v/42.html")),"old short form");
  check("see https://www.tiktok.com/@a/video/9 ok".equals(ShareLinks.cleanLong("see https://www.tiktok.com/@a/video/9?u_code=x ok")),"clean inside text");
  check("https://example.com/a?b=c".equals(ShareLinks.cleanLong("https://example.com/a?b=c")),"other sites untouched");
  check("https://vm.tiktok.com/abc".equals(ShareLinks.cleanLong("https://vm.tiktok.com/abc")),"short links left for resolution");
  ClipboardManager manager=new ClipboardManager();
  ClipData clip=ClipData.newPlainText("", "https://www.tiktok.com/@a/video/7?u_code=x");
  ShareLinks.setPrimaryClip(manager,clip);
  check("https://www.tiktok.com/@a/video/7".equals(manager.clip.text),"clipboard cleaned");
  ClipData other=ClipData.newPlainText("", "https://example.com/a?b=c");
  ShareLinks.setPrimaryClip(manager,other);
  check(other==manager.clip,"other links passed as they came");
  ShareLinks.setEnabled(false);
  ShareLinks.setPrimaryClip(manager,clip);
  check(clip==manager.clip,"switch off leaves TikTok alone");
 }
}''',
}


class CleanLinksTest(unittest.TestCase):
    @unittest.skipUnless(shutil.which('javac') and shutil.which('java'), 'JDK required')
    def test_java_link_cleaning(self):
        sources = dict(STUBS)
        sources['mi/tiktokmi/ShareLinks.java'] = (ROOT / 'inject/java/mi/tiktokmi/ShareLinks.java').read_text(encoding='utf-8')
        with tempfile.TemporaryDirectory() as folder:
            for name, source in sources.items():
                path = pathlib.Path(folder) / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(source, encoding='utf-8')
            files = [str(pathlib.Path(folder) / name) for name in sources]
            result = subprocess.run(['javac', '-source', '8', '-target', '8', '-encoding', 'UTF-8', '-d', folder, *files],
                                    capture_output=True, text=True)
            self.assertEqual(0, result.returncode, result.stderr)
            result = subprocess.run(['java', '-cp', folder, 'mi.tiktokmi.Test'], capture_output=True, text=True)
            self.assertEqual(0, result.returncode, result.stderr)

    def test_hook_is_declared_and_rewrites_both_forms(self):
        target = 'Lmi/tiktokmi/ShareLinks;->setPrimaryClip(Landroid/content/ClipboardManager;Landroid/content/ClipData;)V'
        self.assertIn(target, dexpatch.rewrite_targets())
        with tempfile.TemporaryDirectory() as folder:
            smali = pathlib.Path(folder) / 'Clip.smali'
            smali.write_text(
                '.method a()V\n'
                '    invoke-virtual {v0}, Landroid/content/ClipboardManager;->setPrimaryClip(Landroid/content/ClipData;)V\n'
                '    invoke-virtual/range {v1 .. v2}, Landroid/content/ClipboardManager;->setPrimaryClip(Landroid/content/ClipData;)V\n'
                '.end method\n', encoding='utf-8')
            self.assertEqual({'clean links': 2}, dexpatch.rewrite_clipboard(folder))
            text = smali.read_text(encoding='utf-8')
            self.assertNotIn('invoke-virtual', text)
            self.assertEqual(2, text.count('invoke-static'))
            self.assertEqual(2, text.count(target))


if __name__ == '__main__':
    unittest.main()
