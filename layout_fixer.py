# -*- coding: utf-8 -*-
"""
مصحح لغة الكيبورد (عربي <-> انكليزي)

إذا كتبت نص واللغة غلط (مثلاً "ihgl" بدل "اهلا" أو "اثممخ" بدل "hello"):
  1) حدد النص الغلط (أو لا تحدد شي، وراح يصلح السطر الحالي من بدايته للمؤشر)
  2) دوس  Ctrl + Shift + Space   (أو زر Pause)
البرنامج يحول النص للغة الصحيحة ويبدل لغة الكيبورد تلقائياً.

للإغلاق:  Ctrl + Alt + Shift + X

يشتغل من أيقونة جنب الساعة (pystray).

التصحيح التلقائي: إذا كتبت كلمة واللغة غلط، تتصلح أول ما تدوس مسافة
(نستخدم قاموس عربي وانكليزي حتى نعرف الكلمة الصح).
"""
import ctypes
import ctypes.wintypes as wt
import sys
import time

# ----------------------------------------------------------------------------
# جدول الحروف (كيبورد عربي 101 القياسي في ويندوز)
# ----------------------------------------------------------------------------
EN_TO_AR = {
    # بدون Shift
    "`": "ذ",
    "q": "ض", "w": "ص", "e": "ث", "r": "ق", "t": "ف", "y": "غ", "u": "ع",
    "i": "ه", "o": "خ", "p": "ح", "[": "ج", "]": "د",
    "a": "ش", "s": "س", "d": "ي", "f": "ب", "g": "ل", "h": "ا", "j": "ت",
    "k": "ن", "l": "م", ";": "ك", "'": "ط",
    "z": "ئ", "x": "ء", "c": "ؤ", "v": "ر", "b": "لا", "n": "ى", "m": "ة",
    ",": "و", ".": "ز", "/": "ظ",
    # مع Shift
    "~": "ّ",
    "Q": "َ", "W": "ً", "E": "ُ", "R": "ٌ", "T": "لإ", "Y": "إ", "U": "‘",
    "I": "÷", "O": "×", "P": "؛", "{": "<", "}": ">",
    "A": "ِ", "S": "ٍ", "D": "]", "F": "[", "G": "لأ", "H": "أ", "J": "ـ",
    "K": "،", "L": "/", ":": ":", '"': '"',
    "Z": "~", "X": "ْ", "C": "}", "V": "{", "B": "لآ", "N": "آ", "M": "’",
    "<": ",", ">": ".", "?": "؟",
}

# العكس: عربي -> انكليزي. نتجاهل الرموز الانكليزية (مثل . , [ ]) لأنها
# موجودة بالكيبوردين وما نعرف إذا كانت غلط لو لا.
AR_TO_EN = {ar: en for en, ar in EN_TO_AR.items() if not ar.isascii()}
# الحروف المركبة (لا، لأ، لإ، لآ) نفحصها أول
_AR_MULTI = sorted((k for k in AR_TO_EN if len(k) > 1), key=len, reverse=True)


def _is_arabic(ch):
    return "؀" <= ch <= "ۿ" or ch in "‘’÷×"


def _is_latin(ch):
    return ("a" <= ch <= "z") or ("A" <= ch <= "Z")


def detect_target(text):
    """يرجع 'ar' إذا النص مكتوب بالانكليزي (يعني لازم يصير عربي) والعكس."""
    ar = sum(1 for c in text if _is_arabic(c))
    en = sum(1 for c in text if _is_latin(c))
    return "en" if ar > en else "ar"


def convert(text, target=None):
    target = target or detect_target(text)
    out = []
    if target == "ar":
        for ch in text:
            out.append(EN_TO_AR.get(ch, ch))
    else:
        i = 0
        while i < len(text):
            for m in _AR_MULTI:
                if text.startswith(m, i):
                    out.append(AR_TO_EN[m])
                    i += len(m)
                    break
            else:
                out.append(AR_TO_EN.get(text[i], text[i]))
                i += 1
    return "".join(out), target


# ----------------------------------------------------------------------------
# ويندوز (ctypes)
# ----------------------------------------------------------------------------
user32 = ctypes.WinDLL("user32", use_last_error=True)
kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

user32.OpenClipboard.argtypes = [wt.HWND]
user32.GetClipboardData.argtypes = [wt.UINT]
user32.GetClipboardData.restype = wt.HANDLE
user32.SetClipboardData.argtypes = [wt.UINT, wt.HANDLE]
user32.SetClipboardData.restype = wt.HANDLE
user32.GetClipboardSequenceNumber.restype = wt.DWORD
user32.GetForegroundWindow.restype = wt.HWND
user32.PostMessageW.argtypes = [wt.HWND, wt.UINT, wt.WPARAM, wt.LPARAM]
user32.GetKeyboardLayoutList.argtypes = [ctypes.c_int, ctypes.POINTER(wt.HKL)]
user32.GetKeyboardLayout.argtypes = [wt.DWORD]
user32.GetKeyboardLayout.restype = wt.HKL
user32.GetWindowThreadProcessId.argtypes = [wt.HWND, ctypes.POINTER(wt.DWORD)]
user32.GetWindowThreadProcessId.restype = wt.DWORD
user32.MessageBoxW.argtypes = [wt.HWND, wt.LPCWSTR, wt.LPCWSTR, wt.UINT]
user32.PostThreadMessageW.argtypes = [wt.DWORD, wt.UINT, wt.WPARAM, wt.LPARAM]
kernel32.GlobalAlloc.argtypes = [wt.UINT, ctypes.c_size_t]
kernel32.GlobalAlloc.restype = wt.HGLOBAL
kernel32.GlobalLock.argtypes = [wt.HGLOBAL]
kernel32.GlobalLock.restype = ctypes.c_void_p
kernel32.GlobalUnlock.argtypes = [wt.HGLOBAL]
kernel32.GlobalFree.argtypes = [wt.HGLOBAL]
kernel32.CreateMutexW.argtypes = [ctypes.c_void_p, wt.BOOL, wt.LPCWSTR]
kernel32.CreateMutexW.restype = wt.HANDLE

CF_UNICODETEXT = 13
GMEM_MOVEABLE = 0x0002
KEYEVENTF_KEYUP = 0x0002
WM_HOTKEY = 0x0312
WM_INPUTLANGCHANGEREQUEST = 0x0050
MOD_ALT, MOD_CONTROL, MOD_SHIFT, MOD_NOREPEAT = 0x1, 0x2, 0x4, 0x4000
VK_SHIFT, VK_CONTROL, VK_MENU, VK_LWIN, VK_RWIN = 0x10, 0x11, 0x12, 0x5B, 0x5C
VK_SPACE, VK_PAUSE, VK_HOME, VK_C, VK_V, VK_X = 0x20, 0x13, 0x24, 0x43, 0x56, 0x58


def _open_clipboard():
    for _ in range(20):
        if user32.OpenClipboard(None):
            return True
        time.sleep(0.02)
    return False


def get_clipboard():
    if not _open_clipboard():
        return None
    try:
        h = user32.GetClipboardData(CF_UNICODETEXT)
        if not h:
            return None
        p = kernel32.GlobalLock(h)
        if not p:
            return None
        try:
            return ctypes.wstring_at(p)
        finally:
            kernel32.GlobalUnlock(h)
    finally:
        user32.CloseClipboard()


def set_clipboard(text):
    if not _open_clipboard():
        return False
    try:
        user32.EmptyClipboard()
        data = ctypes.create_unicode_buffer(text)
        size = ctypes.sizeof(data)
        h = kernel32.GlobalAlloc(GMEM_MOVEABLE, size)
        p = kernel32.GlobalLock(h)
        ctypes.memmove(p, data, size)
        kernel32.GlobalUnlock(h)
        if not user32.SetClipboardData(CF_UNICODETEXT, h):
            kernel32.GlobalFree(h)
            return False
        return True
    finally:
        user32.CloseClipboard()


KEYFIX_MARK = 0x4B465846  # علامة على الأزرار اللي البرنامج نفسه يضغطها


def key(vk, up=False):
    user32.keybd_event(vk, 0, KEYEVENTF_KEYUP if up else 0, KEYFIX_MARK)


def combo(*vks):
    for vk in vks:
        key(vk)
    for vk in reversed(vks):
        key(vk, up=True)


def wait_modifiers_released(timeout=2.0):
    """ننتظر تشيل إيدك من Ctrl/Shift/Alt حتى ما تتخربط الأزرار."""
    end = time.time() + timeout
    while time.time() < end:
        if not any(user32.GetAsyncKeyState(vk) & 0x8000
                   for vk in (VK_SHIFT, VK_CONTROL, VK_MENU, VK_LWIN, VK_RWIN)):
            return
        time.sleep(0.01)


def copy_and_wait(keys, timeout=0.5):
    seq = user32.GetClipboardSequenceNumber()
    combo(*keys)
    end = time.time() + timeout
    while time.time() < end:
        if user32.GetClipboardSequenceNumber() != seq:
            time.sleep(0.03)
            return get_clipboard()
        time.sleep(0.01)
    return None


def switch_layout(target):
    """يبدل لغة الكيبورد للنافذة الحالية (0x01 = عربي، 0x09 = انكليزي)."""
    lang = 0x01 if target == "ar" else 0x09
    n = user32.GetKeyboardLayoutList(0, None)
    arr = (wt.HKL * n)()
    user32.GetKeyboardLayoutList(n, arr)
    for hkl in arr:
        if hkl and (hkl & 0x3FF) == lang:  # primary language id
            hwnd = user32.GetForegroundWindow()
            lparam = hkl - (1 << 64) if hkl >= (1 << 63) else hkl
            user32.PostMessageW(hwnd, WM_INPUTLANGCHANGEREQUEST, 0, lparam)
            return True
    return False


def fix_selection():
    wait_modifiers_released()
    old_clip = get_clipboard()

    text = copy_and_wait((VK_CONTROL, VK_C))
    if not text:
        # ماكو تحديد: نحدد من بداية السطر لمكان المؤشر
        combo(VK_SHIFT, VK_HOME)
        time.sleep(0.03)
        text = copy_and_wait((VK_CONTROL, VK_C))
    if not text:
        user32.MessageBeep(0x10)
        return

    fixed, target = convert(text)
    if fixed != text:
        set_clipboard(fixed)
        combo(VK_CONTROL, VK_V)
        time.sleep(0.15)
    switch_layout(target)

    if old_clip is not None:
        time.sleep(0.1)
        set_clipboard(old_clip)


# ----------------------------------------------------------------------------
# التصحيح التلقائي أثناء الكتابة
# نراقب الأزرار اللي تندك (مو الحروف)، وبكل مسافة نشوف الكلمة:
# إذا مو موجودة بقاموس لغتها، وبالكيبورد الثاني تطلع كلمة حقيقية، نصلحها.
# ما نخزن ولا نرسل أي شي، بس آخر كلمتين بالذاكرة.
# ----------------------------------------------------------------------------
import re
import threading
import queue

US_KEYS = {vk: (chr(vk).lower(), chr(vk)) for vk in range(0x41, 0x5B)}
US_KEYS.update({
    0xBA: (";", ":"), 0xBB: ("=", "+"), 0xBC: (",", "<"), 0xBD: ("-", "_"),
    0xBE: (".", ">"), 0xBF: ("/", "?"), 0xC0: ("`", "~"), 0xDB: ("[", "{"),
    0xDC: ("\\", "|"), 0xDD: ("]", "}"), 0xDE: ("'", '"'),
})
_AR_PUNCT = "؟،,.!:؛"
_EN_PUNCT = ".,;:!?'\""


def norm_ar(w):
    w = re.sub("[\u064B-\u0652\u0640]", "", w)
    return w.translate(str.maketrans("أإآىة", "ااايه"))


class Dictionaries:
    def __init__(self):
        def load(name):
            try:
                with open(resource_path(name), encoding="utf-8") as f:
                    return f.read().split("\n")
            except OSError:
                return []
        en, ar = load("words_en.txt"), load("words_ar.txt")
        self.en_rank = {w: i for i, w in enumerate(en)}
        self.ar_rank = {w: i for i, w in enumerate(ar)}

    def rank(self, word, lang):
        """ترتيب الكلمة بالقاموس (0 = الأشهر)، أو None إذا مو موجودة."""
        if lang == "en":
            w = word.lower()
            r = self.en_rank.get(w)
            return r if r is not None else self.en_rank.get(w.strip(_EN_PUNCT))
        w = norm_ar(word)
        r = self.ar_rank.get(w)
        return r if r is not None else self.ar_rank.get(w.strip(_AR_PUNCT))


def keys_to_text(keys, lang):
    out = []
    for vk, shift, caps in keys:
        base, shifted = US_KEYS[vk]
        if lang == "en":
            up = (shift != caps) if base.isalpha() else shift
            out.append(shifted if up else base)
        else:
            c = shifted if shift else base
            out.append(EN_TO_AR.get(c, c))
    return "".join(out)


class Word:
    def __init__(self, keys, lang, dicts):
        self.lang = lang
        self.target = "ar" if lang == "en" else "en"
        self.typed = keys_to_text(keys, lang)
        self.alt = keys_to_text(keys, self.target)
        self.typed_rank = dicts.rank(self.typed, lang)
        self.alt_rank = dicts.rank(self.alt, self.target)
        core = self.alt.strip(_EN_PUNCT if self.target == "en" else _AR_PUNCT)
        self.alt_len = len(core)

    def should_fix(self):
        if self.typed_rank is not None or self.alt_rank is None:
            return False
        if self.alt_len >= 3:
            return self.alt_rank < 20000
        return self.alt_len == 2 and self.alt_rank < 1500

    def should_fix_as_prev(self):
        """كلمة قصيرة قبل كلمة تصلحت (مثل "lk" قبل "hgfdj" -> من البيت)."""
        if self.alt_rank is None or self.alt_len < 1:
            return False
        if self.typed_rank is None:
            return True
        if self.alt_rank >= 300:
            return False
        # حرف واحد (مثل b = لا) نادراً يكون كلمة انكليزية، إلا a و I
        single = len(self.typed) == 1 and self.typed.lower() not in ("a", "i")
        return single or self.typed_rank > 5000


class AutoFixer:
    def __init__(self, worker):
        self.enabled = True
        self.worker = worker
        self.dicts = Dictionaries()
        self.keys = []
        self.prev = None          # (Word) الكلمة اللي قبلها، إذا بعدها مسافة وحدة بس
        self.fg = None

    def reset(self):
        self.keys = []
        self.prev = None

    def on_mouse(self):
        self.reset()

    def on_key(self, vk):
        """يرجع True إذا لازم نوقف الزر (المسافة اللي راح نكتبها احنا)."""
        if not self.enabled:
            return False
        fg = user32.GetForegroundWindow()
        if fg != self.fg:
            self.fg = fg
            self.reset()
        down = lambda k: user32.GetAsyncKeyState(k) & 0x8000
        if vk in (VK_SHIFT, 0xA0, 0xA1, 0x14):      # Shift / CapsLock
            return False
        if down(VK_CONTROL) or down(VK_MENU) or down(VK_LWIN) or down(VK_RWIN):
            self.reset()
            return False
        if vk in US_KEYS:
            if len(self.keys) < 40:
                self.keys.append((vk, bool(down(VK_SHIFT)),
                                  bool(user32.GetKeyState(0x14) & 1)))
            return False
        if vk == 0x08:                               # Backspace
            if self.keys:
                self.keys.pop()
            else:
                self.prev = None
            return False
        if vk != VK_SPACE:
            self.reset()
            return False

        keys, self.keys = self.keys, []
        if not keys:
            self.prev = None
            return False
        lang = current_layout_lang(fg)
        if lang not in ("en", "ar"):
            self.prev = None
            return False
        word = Word(keys, lang, self.dicts)
        if not word.should_fix():
            self.prev = word
            return False

        delete, text = len(word.typed), word.alt + " "
        prev, self.prev = self.prev, None
        if prev is not None and prev.lang == lang and prev.should_fix_as_prev():
            delete += len(prev.typed) + 1
            text = prev.alt + " " + text
        self.worker.put(("autofix", delete, text, word.target))
        return True


def current_layout_lang(hwnd):
    tid = user32.GetWindowThreadProcessId(hwnd, None)
    lang = (user32.GetKeyboardLayout(tid) or 0) & 0x3FF
    return {0x01: "ar", 0x09: "en"}.get(lang)


class KEYBDINPUT(ctypes.Structure):
    _fields_ = [("wVk", wt.WORD), ("wScan", wt.WORD), ("dwFlags", wt.DWORD),
                ("time", wt.DWORD), ("dwExtraInfo", ctypes.c_size_t)]


class MOUSEINPUT(ctypes.Structure):
    _fields_ = [("dx", wt.LONG), ("dy", wt.LONG), ("mouseData", wt.DWORD),
                ("dwFlags", wt.DWORD), ("time", wt.DWORD),
                ("dwExtraInfo", ctypes.c_size_t)]


class _INPUTUNION(ctypes.Union):
    _fields_ = [("ki", KEYBDINPUT), ("mi", MOUSEINPUT)]


class INPUT(ctypes.Structure):
    _fields_ = [("type", wt.DWORD), ("u", _INPUTUNION)]


user32.SendInput.argtypes = [wt.UINT, ctypes.POINTER(INPUT), ctypes.c_int]


def send_backspaces_and_text(n_back, text):
    KEYEVENTF_UNICODE = 0x0004
    events = []
    for _ in range(n_back):
        events.append((0x08, 0, 0))
        events.append((0x08, 0, KEYEVENTF_KEYUP))
    for ch in text:
        events.append((0, ord(ch), KEYEVENTF_UNICODE))
        events.append((0, ord(ch), KEYEVENTF_UNICODE | KEYEVENTF_KEYUP))
    arr = (INPUT * len(events))()
    for i, (vk, scan, flags) in enumerate(events):
        arr[i].type = 1  # INPUT_KEYBOARD
        arr[i].u.ki = KEYBDINPUT(vk, scan, flags, 0, KEYFIX_MARK)
    user32.SendInput(len(events), arr, ctypes.sizeof(INPUT))


def worker_loop(q):
    while True:
        job = q.get()
        if job is None:
            return
        try:
            if job[0] == "selection":
                fix_selection()
            elif job[0] == "autofix":
                _, n_back, text, target = job
                send_backspaces_and_text(n_back, text)
                switch_layout(target)
        except Exception:
            user32.MessageBeep(0x10)


APP_NAME = "KeyFix"
APP_TITLE = "KeyFix - مصحح الكيبورد"
APP_VERSION = "1.4.0"
RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
SETTINGS_KEY = r"Software\KeyFix"

HELP_TEXT = (
    "KeyFix " + APP_VERSION + "\n\n"
    "حدد النص اللي انكتب باللغة الغلط ودوس  Ctrl + Shift + Space\n"
    "(أو زر Pause). إذا ما حددت شي، يصلح السطر الحالي.\n\n"
    "Select text typed in the wrong layout and press  Ctrl + Shift + Space\n"
    "(or Pause). With nothing selected, it fixes the current line.\n\n"
    "ihgl  →  اهلا        اثممخ  →  hello\n\n"
    "تشغيل/إطفاء التصحيح التلقائي:  Ctrl + Alt + Shift + A\n"
    "Turn auto-fix on/off:  Ctrl + Alt + Shift + A\n\n"
    "Exit / إغلاق:  Ctrl + Alt + Shift + X"
)


def resource_path(name):
    import os
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, name)


def launch_command():
    import os
    if getattr(sys, "frozen", False):
        return f'"{sys.executable}" --quiet'
    pyw = os.path.join(os.path.dirname(sys.executable), "pythonw.exe")
    return f'"{pyw}" "{os.path.abspath(__file__)}" --quiet'


def get_setting(name, default):
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, SETTINGS_KEY) as k:
            return winreg.QueryValueEx(k, name)[0]
    except OSError:
        return default


def put_setting(name, value):
    import winreg
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, SETTINGS_KEY) as k:
        winreg.SetValueEx(k, name, 0, winreg.REG_DWORD, int(value))


def startup_enabled():
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY) as k:
            winreg.QueryValueEx(k, APP_NAME)
            return True
    except OSError:
        return False


def set_startup(enable):
    import winreg
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0,
                        winreg.KEY_SET_VALUE) as k:
        if enable:
            winreg.SetValueEx(k, APP_NAME, 0, winreg.REG_SZ, launch_command())
        else:
            try:
                winreg.DeleteValue(k, APP_NAME)
            except OSError:
                pass


def message(text, icon=0x40):
    user32.MessageBoxW(None, text, APP_TITLE, icon | 0x10000)  # MB_SETFOREGROUND


class KBDLLHOOKSTRUCT(ctypes.Structure):
    _fields_ = [("vkCode", wt.DWORD), ("scanCode", wt.DWORD), ("flags", wt.DWORD),
                ("time", wt.DWORD), ("dwExtraInfo", ctypes.c_size_t)]


HOOKPROC = ctypes.WINFUNCTYPE(ctypes.c_ssize_t, ctypes.c_int, wt.WPARAM, wt.LPARAM)
user32.SetWindowsHookExW.argtypes = [ctypes.c_int, HOOKPROC, wt.HINSTANCE, wt.DWORD]
user32.SetWindowsHookExW.restype = wt.HHOOK
user32.CallNextHookEx.argtypes = [wt.HHOOK, ctypes.c_int, wt.WPARAM, wt.LPARAM]
user32.CallNextHookEx.restype = ctypes.c_ssize_t
user32.UnhookWindowsHookEx.argtypes = [wt.HHOOK]
kernel32.GetModuleHandleW.argtypes = [wt.LPCWSTR]
kernel32.GetModuleHandleW.restype = wt.HMODULE


class InputThread:
    """خيط واحد يستقبل الاختصارات ويراقب الكيبورد والماوس."""

    def __init__(self, on_exit, worker, autofix, on_toggle_auto=None):
        self.on_exit = on_exit
        self.on_toggle_auto = on_toggle_auto
        self.worker = worker
        self.autofix = autofix
        self.manual_enabled = True
        self.thread_id = None
        self.failed = []
        self.ready = threading.Event()
        threading.Thread(target=self._run, daemon=True).start()
        self.ready.wait(3)

    def _kb(self, code, wparam, lparam):
        if code == 0 and wparam in (0x0100, 0x0104):  # WM_KEYDOWN / WM_SYSKEYDOWN
            k = KBDLLHOOKSTRUCT.from_address(lparam)
            if k.dwExtraInfo != KEYFIX_MARK:          # مو زر ضغطه البرنامج نفسه
                try:
                    if self.autofix.on_key(k.vkCode):
                        return 1
                except Exception:
                    self.autofix.reset()
        return user32.CallNextHookEx(None, code, wparam, lparam)

    def _mouse(self, code, wparam, lparam):
        if code == 0 and wparam in (0x0201, 0x0204, 0x0207):  # أي كلك
            self.autofix.on_mouse()
        return user32.CallNextHookEx(None, code, wparam, lparam)

    def _run(self):
        self.thread_id = kernel32.GetCurrentThreadId()
        hotkeys = {
            1: (MOD_CONTROL | MOD_SHIFT | MOD_NOREPEAT, VK_SPACE),
            2: (MOD_NOREPEAT, VK_PAUSE),
            3: (MOD_CONTROL | MOD_ALT | MOD_SHIFT | MOD_NOREPEAT, VK_X),
            4: (MOD_CONTROL | MOD_ALT | MOD_SHIFT | MOD_NOREPEAT, 0x41),  # A
        }
        self.failed = [i for i, (mod, vk) in hotkeys.items()
                       if not user32.RegisterHotKey(None, i, mod, vk)]
        self._kb_proc, self._mouse_proc = HOOKPROC(self._kb), HOOKPROC(self._mouse)
        hmod = kernel32.GetModuleHandleW(None)
        hooks = [user32.SetWindowsHookExW(13, self._kb_proc, hmod, 0),     # WH_KEYBOARD_LL
                 user32.SetWindowsHookExW(14, self._mouse_proc, hmod, 0)]  # WH_MOUSE_LL
        self.ready.set()
        msg = wt.MSG()
        while user32.GetMessageW(ctypes.byref(msg), None, 0, 0) > 0:
            if msg.message != WM_HOTKEY:
                continue
            if msg.wParam in (1, 2) and self.manual_enabled:
                self.autofix.reset()
                self.worker.put(("selection",))
            elif msg.wParam == 3:
                self.on_exit()
            elif msg.wParam == 4 and self.on_toggle_auto:
                self.on_toggle_auto()
        for h in hooks:
            if h:
                user32.UnhookWindowsHookEx(h)
        for i in hotkeys:
            user32.UnregisterHotKey(None, i)

    def stop(self):
        if self.thread_id:
            user32.PostThreadMessageW(self.thread_id, 0x0012, 0, 0)  # WM_QUIT


kernel32.CreateEventW.argtypes = [ctypes.c_void_p, wt.BOOL, wt.BOOL, wt.LPCWSTR]
kernel32.CreateEventW.restype = wt.HANDLE
kernel32.OpenEventW.argtypes = [wt.DWORD, wt.BOOL, wt.LPCWSTR]
kernel32.OpenEventW.restype = wt.HANDLE
kernel32.SetEvent.argtypes = [wt.HANDLE]
kernel32.CloseHandle.argtypes = [wt.HANDLE]
kernel32.WaitForSingleObject.argtypes = [wt.HANDLE, wt.DWORD]
SHOW_EVENT = r"Local\KeyFix_ShowWindow"

# ألوان النافذة
C_BG, C_CARD, C_TEXT, C_MUTED = "#F4F6F6", "#FFFFFF", "#1B2B2A", "#6B7A79"
C_ACCENT, C_KEY = "#16786E", "#E8F3F1"
FONT = "Segoe UI"


def ask_running_instance_to_show():
    h = kernel32.OpenEventW(0x0002, False, SHOW_EVENT)  # EVENT_MODIFY_STATE
    if h:
        kernel32.SetEvent(h)
        kernel32.CloseHandle(h)
        return True
    return False


class MainWindow:
    def __init__(self, root, app):
        import tkinter as tk
        from PIL import Image, ImageTk
        self.tk, self.root, self.app = tk, root, app
        root.title("KeyFix")
        root.configure(bg=C_BG)
        root.resizable(False, False)
        try:
            root.iconbitmap(resource_path("icon.ico"))
        except Exception:
            pass
        root.protocol("WM_DELETE_WINDOW", self.hide)

        logo = Image.open(resource_path("icon.ico")).convert("RGBA").resize((56, 56), Image.LANCZOS)
        self._logo = ImageTk.PhotoImage(logo)

        pad = dict(padx=22)
        # ---- الرأس ----
        head = tk.Frame(root, bg=C_BG)
        head.pack(fill="x", pady=(20, 12), **pad)
        tk.Label(head, image=self._logo, bg=C_BG).pack(side="right")
        titles = tk.Frame(head, bg=C_BG)
        titles.pack(side="right", padx=(0, 12))
        tk.Label(titles, text="KeyFix", font=(FONT, 20, "bold"), fg=C_TEXT,
                 bg=C_BG).pack(anchor="e")
        tk.Label(titles, text="مصحح لغة الكيبورد",
                 font=(FONT, 10), fg=C_MUTED, bg=C_BG).pack(anchor="e")
        tk.Label(titles, text="Arabic ⇄ English", font=(FONT, 9), fg=C_MUTED,
                 bg=C_BG).pack(anchor="e")

        # ---- طريقة الاستخدام ----
        card = self._card("طريقة الاستخدام")
        tk.Label(card, text="حدد النص اللي انكتب باللغة الغلط، ودوس:‏",
                 font=(FONT, 11), fg=C_TEXT, bg=C_CARD).pack(anchor="e")
        keys = tk.Frame(card, bg=C_CARD)
        keys.pack(pady=(10, 10))
        for i, k in enumerate(("Ctrl", "Shift", "Space")):
            if i:
                tk.Label(keys, text="+", font=(FONT, 12), fg=C_MUTED,
                         bg=C_CARD).pack(side="left", padx=4)
            tk.Label(keys, text=k, font=(FONT, 12, "bold"), fg=C_ACCENT, bg=C_KEY,
                     padx=12, pady=4).pack(side="left")
        ex = tk.Frame(card, bg=C_CARD)
        ex.pack()
        for a, b in (("ihgl", "اهلا"), ("اثممخ", "hello")):
            tk.Label(ex, text=a, font=("Consolas", 11), fg="#B3261E", bg=C_CARD).pack(side="left")
            tk.Label(ex, text=" → ", font=(FONT, 11), fg=C_MUTED, bg=C_CARD).pack(side="left")
            tk.Label(ex, text=b, font=(FONT, 11, "bold"), fg=C_ACCENT, bg=C_CARD).pack(side="left", padx=(0, 26))
        tk.Label(card, text="إذا ما حددت شي، يصلح السطر الحالي.‏",
                 font=(FONT, 9), fg=C_MUTED, bg=C_CARD).pack(anchor="e", pady=(8, 0))

        # ---- الإعدادات ----
        card = self._card("الإعدادات")
        self.v_manual = tk.BooleanVar()
        self.v_auto = tk.BooleanVar()
        self.v_startup = tk.BooleanVar()
        self._option(card, self.v_manual, "اختصار التحويل مفعّل", "Ctrl + Shift + Space",
                     app.toggle_manual)
        self._option(card, self.v_auto, "تصحيح تلقائي وانت تكتب",
                     "يصلح الكلمة أول ما تدوس مسافة  ·  Ctrl+Alt+Shift+A", app.toggle_auto)
        self._option(card, self.v_startup, "يشتغل ويا الويندوز", "يفتح وحده جنب الساعة",
                     app.toggle_startup)

        # ---- الأزرار ----
        foot = tk.Frame(root, bg=C_BG)
        foot.pack(fill="x", pady=(6, 18), **pad)
        self._button(foot, "إخفاء", self.hide, primary=True).pack(side="right")
        self._button(foot, "إغلاق البرنامج", app.quit).pack(side="right", padx=(0, 8))
        tk.Label(foot, text="v" + APP_VERSION, font=(FONT, 8), fg=C_MUTED,
                 bg=C_BG).pack(side="left")
        tk.Label(root, text="بعد الإخفاء يبقى شغال جنب الساعة",
                 font=(FONT, 8), fg=C_MUTED, bg=C_BG).pack(anchor="e", padx=22, pady=(0, 12))
        self.refresh()

    def _card(self, title):
        tk = self.tk
        tk.Label(self.root, text=title, font=(FONT, 10, "bold"), fg=C_MUTED,
                 bg=C_BG).pack(anchor="e", padx=24, pady=(4, 4))
        card = tk.Frame(self.root, bg=C_CARD, padx=18, pady=14,
                        highlightthickness=1, highlightbackground="#E1E6E5")
        card.pack(fill="x", padx=22, pady=(0, 12))
        return card

    def _option(self, parent, var, title, sub, command):
        tk = self.tk
        row = tk.Frame(parent, bg=C_CARD)
        row.pack(fill="x", pady=5)
        cb = tk.Checkbutton(row, variable=var, command=command, bg=C_CARD,
                            activebackground=C_CARD, selectcolor=C_CARD, cursor="hand2")
        cb.pack(side="right", anchor="n")
        text = tk.Frame(row, bg=C_CARD)
        text.pack(side="right", fill="x", expand=True)
        t = tk.Label(text, text=title, font=(FONT, 11), fg=C_TEXT, bg=C_CARD, cursor="hand2")
        t.pack(anchor="e")
        s = tk.Label(text, text=sub, font=(FONT, 9), fg=C_MUTED, bg=C_CARD, cursor="hand2")
        s.pack(anchor="e")
        for w in (t, s):
            w.bind("<Button-1>", lambda _e: cb.invoke())

    def _button(self, parent, text, command, primary=False):
        bg, fg = (C_ACCENT, "white") if primary else ("#E3E8E7", C_TEXT)
        return self.tk.Button(parent, text=text, command=command, font=(FONT, 10, "bold"),
                              bg=bg, fg=fg, activebackground=bg, activeforeground=fg,
                              relief="flat", bd=0, padx=18, pady=7, cursor="hand2")

    def refresh(self):
        self.v_manual.set(self.app.inp.manual_enabled)
        self.v_auto.set(self.app.autofix.enabled)
        self.v_startup.set(startup_enabled())

    def show(self):
        self.refresh()
        self.root.deiconify()
        self.root.update_idletasks()
        w, h = self.root.winfo_reqwidth(), self.root.winfo_reqheight()
        x = (self.root.winfo_screenwidth() - w) // 2
        y = (self.root.winfo_screenheight() - h) // 3
        self.root.geometry(f"+{x}+{y}")
        self.root.lift()
        self.root.attributes("-topmost", True)
        self.root.after(300, lambda: self.root.attributes("-topmost", False))
        self.root.focus_force()

    def hide(self):
        self.root.withdraw()
        if not self.app.hide_tip_shown:
            self.app.hide_tip_shown = True
            self.app.notify("KeyFix بعده شغال جنب الساعة\n"
                            "KeyFix is still running in the tray")


class App:
    def __init__(self, quiet):
        import tkinter as tk
        import pystray
        from PIL import Image

        self.ui = queue.Queue()          # كل التغييرات تصير بخيط النافذة
        self.hide_tip_shown = False
        self.jobs = queue.Queue()
        threading.Thread(target=worker_loop, args=(self.jobs,), daemon=True).start()
        self.autofix = AutoFixer(self.jobs)
        self.autofix.enabled = bool(get_setting("AutoFix", 0))
        self.inp = InputThread(on_exit=lambda: self.ui.put(self.quit), worker=self.jobs,
                               autofix=self.autofix,
                               on_toggle_auto=lambda: self.ui.put(self.toggle_auto))

        self.root = tk.Tk()
        self.root.withdraw()
        self.window = MainWindow(self.root, self)

        self.img_on = Image.open(resource_path("icon.ico"))
        self.img_off = self.img_on.convert("LA").convert("RGBA")
        later = lambda fn: (lambda *_: self.ui.put(fn))
        menu = pystray.Menu(
            pystray.MenuItem("فتح KeyFix / Open", later(self.window.show), default=True),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("اختصار Ctrl+Shift+Space / Shortcut", later(self.toggle_manual),
                             checked=lambda _: self.inp.manual_enabled),
            pystray.MenuItem("تصحيح تلقائي / Auto-fix while typing", later(self.toggle_auto),
                             checked=lambda _: self.autofix.enabled),
            pystray.MenuItem("يشتغل مع ويندوز / Start with Windows", later(self.toggle_startup),
                             checked=lambda _: startup_enabled()),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("إغلاق / Exit", later(self.quit)),
        )
        self.icon = pystray.Icon(APP_NAME, self.img_on, "KeyFix", menu)
        self.icon.run_detached()

        # إذا أحد فتح البرنامج مرة ثانية، تطلع النافذة
        self.show_event = kernel32.CreateEventW(None, False, False, SHOW_EVENT)
        threading.Thread(target=self._wait_show, daemon=True).start()

        self.root.after(50, self._poll)
        if not quiet:
            self.root.after(100, self.window.show)

    def _wait_show(self):
        while kernel32.WaitForSingleObject(self.show_event, 0xFFFFFFFF) == 0:
            self.ui.put(self.window.show)

    def _poll(self):
        try:
            while True:
                self.ui.get_nowait()()
        except queue.Empty:
            pass
        self.root.after(50, self._poll)

    def notify(self, text):
        try:
            self.icon.notify(text, "KeyFix")
        except Exception:
            pass

    def _changed(self):
        self.window.refresh()
        on = self.autofix.enabled or self.inp.manual_enabled
        self.icon.icon = self.img_on if on else self.img_off
        self.icon.update_menu()

    def toggle_auto(self):
        self.autofix.enabled = not self.autofix.enabled
        self.autofix.reset()
        put_setting("AutoFix", self.autofix.enabled)
        self._changed()
        if self.autofix.enabled:
            self.notify("التصحيح التلقائي: شغال ✔\nAuto-fix: ON")
        else:
            self.notify("التصحيح التلقائي: طافي ✖\nAuto-fix: OFF")

    def toggle_manual(self):
        self.inp.manual_enabled = not self.inp.manual_enabled
        self._changed()

    def toggle_startup(self):
        set_startup(not startup_enabled())
        self._changed()

    def quit(self):
        self.inp.stop()
        self.jobs.put(None)
        try:
            self.icon.stop()
        except Exception:
            pass
        self.root.destroy()

    def run(self):
        self.root.mainloop()


def main():
    quiet = "--quiet" in sys.argv
    kernel32.CreateMutexW(None, False, r"Local\KeyFix_SingleInstance")
    if ctypes.get_last_error() == 183:  # ERROR_ALREADY_EXISTS
        # البرنامج شغال من قبل: نطلّع نافذته ونطلع
        if not quiet and not ask_running_instance_to_show():
            message("KeyFix شغال من قبل - شوفه جنب الساعة\n"
                    "KeyFix is already running (see the tray, near the clock).")
        return

    # أول مرة: يشتغل مع ويندوز وحده. بعدين نحدّث المسار إذا الملف انتقل.
    if not get_setting("Configured", 0):
        set_startup(True)
        put_setting("Configured", 1)
        put_setting("AutoFix", 0)   # التصحيح التلقائي طافي من البداية
    elif startup_enabled():
        set_startup(True)

    App(quiet).run()


if __name__ == "__main__":
    main()
