import importlib.util
import os
import sys
import atexit
import ctypes
import tkinter as tk
import platform
import psutil
import pyperclip
import shutil
import win32com.client
import pythoncom
import re
from pycaw.pycaw import AudioUtilities

System = tk.Tk()
System.title('System')
System.withdraw()

infomation = {
    'CPU Infomation': platform.processor(),
    'CPU usage rate': psutil.cpu_count(logical=True),
    'System Infomation': f'{platform.system()} {platform.version()[:platform.version().index(".")]}',
    'Memory': f'{psutil.virtual_memory().total / (1024 ** 3):.1f} GB',
    'screen_w': System.winfo_screenwidth(),
    'screen_h': System.winfo_screenheight(), 
    'DPI':round(System.winfo_fpixels('1i') / 96) * 100
}
System.destroy()

def __import__(path=None, name=None):
    dirs = ['Lib', 'Library', 'include', 'import']
    target = path
    if not os.path.splitext(target)[1]: target += '.py'
    f = globals().get('__file__')
    here = os.path.dirname(os.path.abspath(f)) if f else os.path.dirname(os.path.abspath(sys.argv[0]))
    full = None
    if os.path.isabs(target): full = target if os.path.isfile(target) else None
    else:
        for base in (here, os.getcwd()):
            cand = os.path.join(base, target)
            if os.path.isfile(cand):
                full = cand
                break
    if full is None:
        want = os.path.basename(target).lower()
        for base in (here, os.getcwd()):
            try: entries = os.listdir(base)
            except OSError: continue
            if want in [e.lower() for e in entries]:
                full = os.path.join(base, next(e for e in entries if e.lower() == want))
                break
            for e in entries:
                d = os.path.join(base, e)
                if e.lower() not in dirs or not os.path.isdir(d): continue
                try: subs = os.listdir(d)
                except OSError: continue
                for s in subs:
                    if s.lower() == want and os.path.isfile(os.path.join(d, s)):
                        full = os.path.join(d, s)
                        break
                if full: break
            if full: break
    if full is None: raise FileNotFoundError(f"找不到 {os.path.basename(target)}，已在 {here} 的 {dirs} 中搜索")
    name = name or os.path.splitext(os.path.basename(full))[0]
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, full)
    if spec is None or spec.loader is None: raise ImportError(f"不是可导入的 Python 文件: {full}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    try: spec.loader.exec_module(mod)
    except BaseException:
        sys.modules.pop(name, None)
        raise
    return mod

def __init__(dpi=True, com=True, console=True, admin=False, title=None):
    """一次性初始化：DPI 感知 / COM / 控制台 UTF-8 + ANSI / 可选提权。可重复调用，只生效一次。"""
    st = getattr(__init__, '_st', None)
    if st is not None: return st
    st = {}
    # 0. 提权（必须在最前，提权后本进程会退出，由新进程继续）
    if admin and not ctypes.windll.shell32.IsUserAnAdmin():
        exe = sys.executable
        if sys.argv[0].lower().endswith('.pyw'): exe = exe.replace('python.exe', 'pythonw.exe')
        params = ' '.join(f'"{a}"' for a in sys.argv)
        ctypes.windll.shell32.ShellExecuteW(None, 'runas', exe, params, None, 1)
        sys.exit(0)
    st['admin'] = bool(ctypes.windll.shell32.IsUserAnAdmin())
    
    # 1. DPI 感知：Per-Monitor V2 → Per-Monitor → System，逐级回退
    if dpi:
        st['dpi'] = None
        for name, fn in (
            ('per-monitor-v2', lambda: ctypes.windll.user32.SetProcessDpiAwarenessContext(-4)),
            ('per-monitor', lambda: ctypes.windll.shcore.SetProcessDpiAwareness(2)),
            ('system', lambda: ctypes.windll.user32.SetProcessDPIAware()),
        ):
            try:
                fn()
                st['dpi'] = name
                break
            except Exception: continue
        try: st['dpi_percent'] = ctypes.windll.user32.GetDpiForSystem() * 100 // 96
        except Exception: st['dpi_percent'] = None

    # 2. 本线程 COM（pycaw / SAPI / comtypes 都要）
    if com:
        try:
            import pythoncom
            pythoncom.CoInitialize()
            atexit.register(pythoncom.CoUninitialize)
            st['com'] = 'pythoncom'
        except Exception:
            try:
                import comtypes
                comtypes.CoInitialize()
                atexit.register(comtypes.CoUninitialize)
                st['com'] = 'comtypes'
            except Exception: st['com'] = None

    # 3. 控制台：UTF-8 输出 + ANSI 颜色 + 标题
    if console:
        for s in (sys.stdout, sys.stderr):
            try: s.reconfigure(encoding='utf-8', errors='replace')
            except Exception: pass
        os.environ.setdefault('PYTHONUTF8', '1')
        os.environ.setdefault('PYGAME_HIDE_SUPPORT_PROMPT', '1')
        try:
            k = ctypes.windll.kernel32
            h = k.GetStdHandle(-11)
            mode = ctypes.c_uint32()
            if k.GetConsoleMode(h, ctypes.byref(mode)):
                k.SetConsoleMode(h, mode.value | 0x0004)
                st['ansi'] = True
        except Exception: st['ansi'] = False
        if title:
            try: ctypes.windll.kernel32.SetConsoleTitleW(title)
            except Exception: pass

    __init__._st = st
    return st

def Get_DPI_Power(): return infomation['DPI']
def Get_CPU_Infomation(): return infomation['CPU Infomation']
def Get_CPU_usage_rate(): return infomation['CPU usage rate']
def Get_System_Infomation(): return infomation['System Infomation']
def Get_Memory(): return infomation['Memory']
def Get_screen_w(): return infomation['screen_w']
def Get_screen_h(): return infomation['screen_h']

def Get_Administrtor_permissions():
    if not ctypes.windll.shell32.IsUserAnAdmin():
        if sys.argv[0].endswith('.pyw'):
            exe = sys.executable.replace("python.exe", "pythonw.exe")
        else:
            exe = sys.executable
        params = " ".join(f'"{arg}"' for arg in sys.argv)
        ctypes.windll.shell32.ShellExecuteW(None, "runas", exe, params, None, 1)
        sys.exit(0)

class file:
    def Self(): return os.path.abspath(sys.argv[0])
    def Self_dir(): return os.path.dirname(file.Self())
    
    def startup(path):
        os.startfile(path)

    def delete(path):
        try: shutil.rmtree(path)
        except NotADirectoryError: os.remove(path)
        except Exception: raise FileNotFoundError(Exception)

    def copy(file, dir):
        shutil.copy2(file, dir)
    
    def listdir(path=r'C:\\'):
        result = []
        for root, dirs, files in os.walk(path):
            for f in files:
                result.append(os.path.join(root, f))
        return result
    def deletes(paths=[]):
        for i in paths:
            if i == list:
                for j in i:
                    file.delete(path=j)
                    continue
            file.delete(path=i)
    def user():
        return os.path.expanduser('~')

    def Find(filename=None, findpath=None, filesnumer=None):
        numer = 0
        returnpath = None
        if filename is None:
            raise SyntaxWarning('Please provide the \'filename\' for WalkUp Studios')
        if filesnumer is None:
            filesnumer = 10000000
        def _is_safe_name(name):
            if len(name) > 150:
                return False
            if not re.match(r'^[\w\u4e00-\u9fa5\s.\-]+$', name):
                return False
            return True
        def _search_in_path(path):
            nonlocal numer, returnpath
            try:
                for root, dirs, files in os.walk(path):
                    if numer >= filesnumer:
                        break
                    dirs[:] = [d for d in dirs if _is_safe_name(d)]
                    if filename in dirs:
                        returnpath = os.path.join(root, filename)
                        return True
                    if filename in files:
                        returnpath = os.path.join(root, filename)
                        return True
                    numer += 1
            except PermissionError:
                pass
            return False
        if findpath is None:
            if hasattr(os, 'listdrives'):
                drives = os.listdrives()
            else:
                drives = [f"{chr(d)}:\\" for d in range(65, 91) if os.path.exists(f"{chr(d)}:\\")]
                
            for drive in drives:
                if _search_in_path(drive):
                    break
        else:
            _search_in_path(findpath)
        return returnpath
    def temp():
        return os.environ.get('TEMP')

class Text:
    def copy(text): pyperclip.copy(text)
    def get(self): return pyperclip.paste()

class vol:
    def get_vol():
        pythoncom.CoInitialize()
        try:
            device = AudioUtilities.GetSpeakers()
            volume = device.EndpointVolume
            return volume.GetMasterVolumeLevelScalar() * 100
        finally: pythoncom.CoUninitialize()
    def set_vol(val):
        val = max(0.0, min(100.0, val)) / 100.0
        pythoncom.CoInitialize()
        try:
            device = AudioUtilities.GetSpeakers()
            volume = device.EndpointVolume
            volume.SetMasterVolumeLevelScalar(val, None)
        finally: pythoncom.CoUninitialize()
    def mute(state: bool, debug=False):
        pythoncom.CoInitialize()
        try:
            device = AudioUtilities.GetSpeakers()
            volume = device.EndpointVolume
            volume.SetMute(1 if state else 0, None)
            if debug: print(f"[mute] 目标={state} 实际={bool(volume.GetMute())}")
        finally: pythoncom.CoUninitialize()
    def say(text): win32com.client.Dispatch("SAPI.SpVoice").Speak(text)