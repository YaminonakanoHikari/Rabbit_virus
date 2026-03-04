import tkinter as tk
import threading
import time
import subprocess
import sys
import os
import signal

# ─── Конфигурация ────────────────────────────────────────────────────────────

WARNING_TEXT = """ВНИМАНИЕ - ЭТО УЧЕБНЫЙ ВИРУС

Данная программа создана исключительно в образовательных целях
для демонстрации поведения вредоносного программного обеспечения.

После запуска произойдёт следующее:
  - Курсор мыши будет заблокирован в центре экрана
  - Каждые 1.5 секунды будут открываться системные приложения
  - На экране появятся всплывающие окна

Для немедленной остановки нажмите F12 или кнопку СТОП.

Запускайте ТОЛЬКО на собственном компьютере и осознанно."""

# Приложения для Linux
APPS = [
    ["konsole"],
    ["dolphin"],
    ["kate"],
    ["firefox"],
    ["code"],
    ["konsole"],
    ["dolphin"],
]

# ─── Состояние ───────────────────────────────────────────────────────────────

running = False
windows = []
spawned_procs = []
root_window = None
status_window = None

# ─── Функции вируса ──────────────────────────────────────────────────────────

def lock_cursor():
    """Блокирует курсор через xdotool (если установлен)"""
    # Получаем размер экрана
    try:
        out = subprocess.check_output(["xdpyinfo"], text=True)
        for line in out.splitlines():
            if "dimensions:" in line:
                dims = line.strip().split()[1].split("x")
                cx, cy = int(dims[0]) // 2, int(dims[1]) // 2
                break
        else:
            cx, cy = 960, 540
    except Exception:
        cx, cy = 960, 540

    while running:
        try:
            subprocess.run(
                ["xdotool", "mousemove", str(cx), str(cy)],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
        except Exception:
            pass
        time.sleep(0.05)


def open_apps():
    """Открывает приложения по очереди"""
    i = 0
    while running:
        app_cmd = APPS[i % len(APPS)]
        try:
            proc = subprocess.Popen(
                app_cmd,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            spawned_procs.append(proc)
        except Exception:
            pass
        i += 1
        time.sleep(1.5)


def spawn_windows():
    """Создаёт всплывающие окна в главном потоке через after()"""
    count = [0]

    def make_next():
        if not running:
            return
        if count[0] >= 20:
            if running:
                status_window.after(1000, make_next)
            return

        win = tk.Toplevel()
        win.title(f"VIRUS ACTIVE #{count[0] + 1}")
        w_x = (count[0] * 50) % 1100
        w_y = (count[0] * 40) % 650
        win.geometry(f"300x130+{w_x}+{w_y}")
        win.configure(bg="#3B0000")
        win.attributes("-topmost", True)
        win.resizable(False, False)

        tk.Label(
            win,
            text=f"VIRUS #{count[0] + 1}",
            bg="#3B0000", fg="#FF4444",
            font=("Monospace", 14, "bold")
        ).pack(pady=(15, 2))

        tk.Label(
            win,
            text="System compromised\n(educational demo only)\nPress F12 to stop",
            bg="#3B0000", fg="#CCCCCC",
            font=("Monospace", 9),
            justify="center"
        ).pack()

        windows.append(win)
        count[0] += 1

        if running:
            status_window.after(400, make_next)

    if status_window:
        status_window.after(400, make_next)


def stop_all():
    global running
    running = False

    # Закрываем спавн-окна
    for w in windows:
        try:
            w.destroy()
        except Exception:
            pass
    windows.clear()

    # Завершаем дочерние процессы
    for proc in spawned_procs:
        try:
            proc.terminate()
        except Exception:
            pass
    spawned_procs.clear()

    # Закрываем статус-окно
    if status_window:
        try:
            status_window.destroy()
        except Exception:
            pass


def start_virus():
    global running, status_window

    running = True

    # Запускаем потоки
    threading.Thread(target=lock_cursor, daemon=True).start()
    threading.Thread(target=open_apps, daemon=True).start()

    # Статус-окно
    status_window = tk.Tk()
    status_window.title("VIRUS ACTIVE")
    status_window.geometry("380x140")
    status_window.configure(bg="#0A0A0A")
    status_window.attributes("-topmost", True)
    status_window.resizable(False, False)

    # Перехват F12 через bind
    status_window.bind_all("<F12>", lambda e: [stop_all()])

    tk.Label(
        status_window,
        text="VIRUS IS RUNNING",
        bg="#0A0A0A", fg="#FF2222",
        font=("Monospace", 15, "bold")
    ).pack(pady=(18, 4))

    tk.Label(
        status_window,
        text="Cursor locked. Apps are opening.\nPress F12 to stop everything.",
        bg="#0A0A0A", fg="#888888",
        font=("Monospace", 9),
        justify="center"
    ).pack()

    tk.Button(
        status_window,
        text="[ STOP - F12 ]",
        command=stop_all,
        bg="#CC0000", fg="white",
        font=("Monospace", 11, "bold"),
        relief="flat",
        padx=12, pady=4,
        cursor="hand2"
    ).pack(pady=10)

    def check_running():
        if not running:
            try:
                status_window.destroy()
            except Exception:
                pass
        else:
            status_window.after(300, check_running)

    status_window.after(300, check_running)

    # Запускаем спавн окон
    spawn_windows()

    status_window.mainloop()


# ─── Окно предупреждения ─────────────────────────────────────────────────────

root_window = tk.Tk()
root_window.title("WARNING - Educational Virus")
root_window.geometry("520x380")
root_window.configure(bg="#0F0F1A")
root_window.resizable(False, False)

tk.Label(
    root_window,
    text=WARNING_TEXT,
    bg="#0F0F1A", fg="#DDDDDD",
    font=("Monospace", 9),
    justify="left",
    wraplength=480,
    padx=20, pady=10
).pack(expand=True)

btn_frame = tk.Frame(root_window, bg="#0F0F1A")
btn_frame.pack(pady=12)


def on_start():
    root_window.destroy()
    start_virus()


tk.Button(
    btn_frame,
    text="[ RUN - I understand the risks ]",
    command=on_start,
    bg="#8B0000", fg="white",
    font=("Monospace", 10, "bold"),
    relief="flat",
    padx=14, pady=6,
    cursor="hand2"
).pack(side="left", padx=10)

tk.Button(
    btn_frame,
    text="[ CANCEL ]",
    command=root_window.destroy,
    bg="#1A3A5C", fg="white",
    font=("Monospace", 10),
    relief="flat",
    padx=14, pady=6,
    cursor="hand2"
).pack(side="left", padx=10)

root_window.mainloop()