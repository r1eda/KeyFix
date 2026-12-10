# KeyFix — مصحح الكيبورد ⌨️ عربي ⇄ English

<p align="center">
  <a href="release/KeyFix.exe?raw=true"><b>⬇️ تحميل KeyFix.exe &nbsp;|&nbsp; Download KeyFix.exe</b></a>
  <br>
  <sub>Windows 10 / 11 · بدون تنصيب · No installation</sub>
</p>

<p align="center">
  <img src="docs/demo-en-to-ar.gif" alt="KeyFix: hgsghl ugd;l → السلام عليكم" width="600">
  <br><br>
  <img src="docs/demo-ar-to-en.gif" alt="KeyFix: اثممخ → hello" width="600">
</p>

<div dir="rtl">

## التحميل
1. اضغط على [**تحميل KeyFix.exe**](release/KeyFix.exe?raw=true).
2. افتح الملف اللي نزل. ما يحتاج تنصيب.
3. إذا طلعتلك رسالة **"Windows protected your PC"**، اضغط **More info** وبعدها **Run anyway**.

## شنو يسوي؟
كتبت جملة وطلعت الكيبورد على اللغة الغلط؟
`hgsghl ugd;l` بدل **السلام عليكم**، أو `اثممخ` بدل **hello**؟

**KeyFix** يصلحها بضغطة وحدة، ويبدل لغة الكيبورد حتى تكمل كتابة.

## طريقة الاستخدام
1. شغّل **KeyFix.exe**. تطلع نافذة البرنامج وبيها الإعدادات، ومن بعدها **يشتغل وحده ويا الويندوز** جنب الساعة.
   - من تسد النافذة يبقى شغال جنب الساعة. حتى ترجعها افتح KeyFix مرة ثانية أو دوس على أيقونته.
2. حدد النص الغلط ودوس **Ctrl + Shift + Space** (أو زر **Pause**). النص يتحول للغة الثانية ويتبدل الكيبورد.
   - إذا ما حددت شي، يصلح السطر الحالي من بدايته لحد المؤشر.

### التصحيح التلقائي (اختياري، طافي من البداية)
إذا شغلته، الكلمة اللي تنكتب باللغة الغلط **تتصلح وحدها أول ما تدوس مسافة**، بدون ما تحدد شي.
مثلاً تكتب `lk hgfdj` فتصير **من البيت**.
تشغله أو تطفيه بـ **Ctrl + Alt + Shift + A**، أو من قائمة الأيقونة.

من أيقونة البرنامج جنب الساعة (كلك يمين):
- **تصحيح تلقائي**: تشغّل أو توقف التصحيح وانت تكتب (طافي من البداية).
- **اختصار Ctrl+Shift+Space**: تشغّل أو توقف التصحيح اليدوي.
- **يشتغل مع ويندوز**: مفعّل من البداية، وتگدر تطفيه.
- **إغلاق**: أو دوس Ctrl + Alt + Shift + X.

## ملاحظات
- يشتغل على ويندوز 10 و 11، وما يحتاج تنصيب.
- لازم يكون عندك الكيبورد العربي والانكليزي مضافين بالويندوز.
- إذا طلعتلك رسالة **"Windows protected your PC"**، اضغط **More info** ثم **Run anyway**. هذا يصير لأن البرنامج جديد وما عليه توقيع رقمي.
- إذا شغلت التصحيح التلقائي: حتى يعرف الكلمة الغلط، البرنامج يراقب الأزرار اللي تدوسها ويحتفظ بآخر كلمتين بس بالذاكرة. ما يخزن ولا يرسل أي شي للإنترنت. لهذا السبب بعض برامج الحماية ممكن تشك بيه.
- الكلمات النادرة أو الأسماء ممكن مرات تتصلح بالغلط. إذا صار هيج دوس Ctrl+Z، أو طفي التصحيح التلقائي من الأيقونة.

</div>

---

## What is it?
Typed a whole sentence in the wrong keyboard layout? `hgsghl ugd;l` instead of **السلام عليكم**, or `اثممخ` instead of **hello**?

**KeyFix** converts it with one shortcut and switches your keyboard layout for you.

## Download
1. Click [**Download KeyFix.exe**](release/KeyFix.exe?raw=true).
2. Open the downloaded file. No installation needed.
3. If you see **"Windows protected your PC"**, click **More info → Run anyway**.

## How to use
1. Run **KeyFix.exe**. Its window opens with the settings, and from then on it **starts with Windows** in the tray.
   - Closing the window keeps it running in the tray. Open KeyFix again or click the tray icon to bring the window back.
2. Select the wrong text and press **Ctrl + Shift + Space** (or **Pause**). The text is converted and the layout is switched.
   - With nothing selected, it fixes the current line up to the cursor.

### Auto-fix (optional, off by default)
When on, a word typed in the wrong layout is **fixed as soon as you press Space**, with no selecting needed.
Turn it on/off with **Ctrl + Alt + Shift + A** or from the tray menu.

Right-click the tray icon for **Auto-fix**, **Shortcut**, **Start with Windows**, **Help** and **Exit**. You can also exit with Ctrl + Alt + Shift + X.

## Notes
- Windows 10/11, no installation needed. Both Arabic and English keyboard layouts must be added in Windows.
- If you see **"Windows protected your PC"**, click **More info → Run anyway**. The app is new and isn't code-signed yet.
- Works offline. With auto-fix on, it watches keystrokes to spot wrong words, and keeps only the last two words in memory; nothing is stored or sent. Some antivirus tools may flag it for that reason.
- Rare words or names may occasionally be converted by mistake: press Ctrl+Z, or turn auto-fix off from the tray.
- Uses the standard Windows **Arabic (101)** layout.

## Build from source
```
pip install pyinstaller pystray pillow
pyinstaller --onefile --windowed --name KeyFix --icon icon.ico --add-data "icon.ico;." --add-data "words_en.txt;." --add-data "words_ar.txt;." layout_fixer.py
```

## Credits
Word lists derived from [FrequencyWords](https://github.com/hermitdave/FrequencyWords) by Hermit Dave (content licensed CC BY-SA 4.0).
"# KeyFix" 
