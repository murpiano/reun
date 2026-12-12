"""Tk settings dialog for the offline Windows 7 build."""

import os
import threading
import tkinter as tk
from tkinter import ttk

from PIL import Image, ImageTk


def run_settings_dialog(current_hotkey, startup_enabled, capture_loop, icon_path):
    colors = {
        'bg': '#101a2c', 'panel': '#1a2740', 'border': '#293b58',
        'text': '#eef2f8', 'subtext': '#8a98b8', 'accent': '#1b9cf0',
    }
    result = [current_hotkey, startup_enabled]
    images = []
    capture_stop = [None]
    root = tk.Tk()
    root.withdraw()
    root.title('REUN — настройки')
    root.resizable(False, False)
    root.attributes('-topmost', True)
    root.configure(bg=colors['bg'])

    if os.path.exists(icon_path):
        logo = Image.open(icon_path).convert('RGBA')
        images.append(ImageTk.PhotoImage(logo.resize((32, 32), Image.LANCZOS)))
        root.iconphoto(True, images[-1])

    frame = tk.Frame(root, bg=colors['bg'], padx=24, pady=20)
    frame.pack(fill='both', expand=True)
    heading = tk.Frame(frame, bg=colors['bg'])
    heading.pack(fill='x')
    if images:
        tk.Label(heading, image=images[0], bg=colors['bg']).pack(side='left', padx=(0, 10))
    tk.Label(heading, text='Настройки REUN', bg=colors['bg'], fg=colors['text'],
             font=('Segoe UI', 13, 'bold')).pack(side='left')

    tk.Frame(frame, bg=colors['border'], height=1).pack(fill='x', pady=(16, 16))
    tk.Label(frame, text='Горячая клавиша', bg=colors['bg'], fg=colors['text'],
             font=('Segoe UI', 10, 'bold')).pack(anchor='w')
    tk.Label(frame, text='Нажмите кнопку и новое сочетание клавиш',
             bg=colors['bg'], fg=colors['subtext'],
             font=('Segoe UI', 9)).pack(anchor='w', pady=(3, 10))

    preview = tk.StringVar(value=current_hotkey.replace('+', ' + ').title())
    style = ttk.Style(root)
    style.theme_use('clam')
    style.configure('REUN.TButton', background=colors['panel'], foreground=colors['text'],
                    bordercolor=colors['accent'], padding=(12, 8), font=('Segoe UI', 10))
    style.map('REUN.TButton', background=[('active', colors['accent'])])
    style.configure('REUN.TCheckbutton', background=colors['bg'],
                    foreground=colors['text'], font=('Segoe UI', 10))
    style.map('REUN.TCheckbutton', background=[('active', colors['bg'])])

    def stop_capture():
        if capture_stop[0] is not None:
            capture_stop[0].set()
            capture_stop[0] = None

    def captured(combo):
        def update():
            stop_capture()
            if combo is not None:
                result[0] = combo
                preview.set(combo.replace('+', ' + ').title())
            capture_button.configure(text='Изменить сочетание')
        try:
            root.after(0, update)
        except RuntimeError:
            pass

    def start_capture():
        if capture_stop[0] is not None:
            return
        stop = threading.Event()
        capture_stop[0] = stop
        capture_button.configure(text='Нажмите сочетание…')
        threading.Thread(target=capture_loop, args=(captured, stop), daemon=True).start()

    tk.Label(frame, textvariable=preview, bg=colors['panel'], fg=colors['accent'],
             font=('Consolas', 12, 'bold'), padx=12, pady=12,
             highlightthickness=1, highlightbackground=colors['accent']).pack(fill='x')
    capture_button = ttk.Button(frame, text='Изменить сочетание', command=start_capture,
                                style='REUN.TButton')
    capture_button.pack(anchor='w', pady=(10, 4))
    tk.Frame(frame, bg=colors['border'], height=1).pack(fill='x', pady=(14, 14))

    startup = tk.BooleanVar(value=startup_enabled)
    ttk.Checkbutton(frame, text='Запускать вместе с Windows', variable=startup,
                    style='REUN.TCheckbutton').pack(anchor='w')
    tk.Frame(frame, bg=colors['border'], height=1).pack(fill='x', pady=(16, 14))

    def finish(save):
        stop_capture()
        if save:
            result[1] = startup.get()
        else:
            result[:] = [current_hotkey, startup_enabled]
        root.destroy()

    buttons = tk.Frame(frame, bg=colors['bg'])
    buttons.pack(fill='x')
    ttk.Button(buttons, text='Сохранить', command=lambda: finish(True),
               style='REUN.TButton').pack(side='left', padx=(0, 8))
    ttk.Button(buttons, text='Отмена', command=lambda: finish(False),
               style='REUN.TButton').pack(side='left')
    root.protocol('WM_DELETE_WINDOW', lambda: finish(False))
    root.update_idletasks()
    x = (root.winfo_screenwidth() - root.winfo_reqwidth()) // 2
    y = (root.winfo_screenheight() - root.winfo_reqheight()) // 2
    root.geometry('+{}+{}'.format(x, y))
    root.deiconify()
    root.mainloop()
    return tuple(result)
