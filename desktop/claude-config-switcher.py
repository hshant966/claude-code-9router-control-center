#!/usr/bin/env python3

import sys
from pathlib import Path
import tkinter as tk
from tkinter import messagebox

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from control_center_core import (
    PRESET_ORDER,
    PRESETS,
    backup_settings_file,
    build_state,
    build_updated_settings,
    detect_active_preset,
    get_active_account,
    is_preset_configured,
    list_recent_backups,
    load_settings,
    restart_router,
    rotate_account,
    start_router,
    stop_router,
    switch_to_preset,
    sync_accounts_to_router,
)


WINDOW_WIDTH = 560
WINDOW_HEIGHT = 680


class ConfigSwitch(tk.Frame):
    def __init__(self, master, name, callback, rotate_callback):
        super().__init__(master, bg=master["bg"], highlightthickness=0)
        self.name = name
        self.callback = callback
        self.rotate_callback = rotate_callback
        self.configured = True

        self.button = tk.Button(
            self,
            text=name,
            width=26,
            height=2,
            relief="flat",
            bd=0,
            font=("TkDefaultFont", 11, "bold"),
            command=self.on_click,
            cursor="hand2",
        )
        self.button.pack(fill="x")

        self.account_label = tk.Label(self, text="", bg=master["bg"], fg="#555555", font=("TkDefaultFont", 9))
        self.account_label.pack()

        self.note_label = tk.Label(self, text="", bg=master["bg"], fg="#7a7a7a", font=("TkDefaultFont", 9, "bold"))
        self.note_label.pack(pady=(4, 0))

        self.rotate_btn = tk.Button(
            self,
            text="Next Account →",
            command=self.on_rotate,
            bg="#e0e0e0",
            fg="#333333",
            relief="flat",
            font=("TkDefaultFont", 8),
            cursor="hand2",
        )

    def on_click(self):
        self.callback(self.name)

    def on_rotate(self):
        self.rotate_callback(self.name)

    def set_state(self, preset_state):
        self.configured = preset_state["configured"]
        active = preset_state["active"]
        account = preset_state.get("account")

        if not self.configured:
            self.button.configure(
                state="disabled",
                bg="#c8c8c8",
                fg="#7a7a7a",
                activebackground="#c8c8c8",
                activeforeground="#7a7a7a",
                disabledforeground="#7a7a7a",
            )
            self.note_label.configure(text="NOT CONFIGURED YET")
        else:
            if active:
                bg = "#2196F3" if self.name == "Qwen (Free)" else "#30b25d"
            else:
                bg = "#8f8f8f"
            self.button.configure(
                state="normal",
                bg=bg,
                fg="#ffffff",
                activebackground=bg,
                activeforeground="#ffffff",
                disabledforeground="#ffffff",
            )
            self.note_label.configure(text="")

        self.account_label.configure(text=f"Account: {account}" if account else "")

        if self.name in {"Codex", "Gemini Bifrost"} and self.configured:
            self.rotate_btn.pack(pady=(2, 5))
        else:
            self.rotate_btn.pack_forget()


class ClaudeConfigSwitcherApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Local Control Center")
        self.root.resizable(False, False)
        self.root.configure(bg="#f2f2f2")
        self.root.geometry(self.centered_geometry(WINDOW_WIDTH, WINDOW_HEIGHT))

        self.active_preset = "Custom/Unknown"
        self.switches = {}

        self.active_label = tk.Label(root, text="ACTIVE: Loading...", bg="#f2f2f2", fg="#202020", font=("TkDefaultFont", 12, "bold"))
        self.active_label.pack(pady=(16, 8))

        self.router_label = tk.Label(root, text="9ROUTER: Checking...", bg="#f2f2f2", fg="#202020", font=("TkDefaultFont", 10, "bold"))
        self.router_label.pack(pady=(0, 6))

        self.password_label = tk.Label(root, text="", bg="#f2f2f2", fg="#555555", font=("TkDefaultFont", 9))
        self.password_label.pack(pady=(0, 10))

        self.router_controls = tk.Frame(root, bg="#f2f2f2")
        self.router_controls.pack(fill="x", padx=24, pady=(0, 10))
        self.add_control_button(self.router_controls, "Start 9Router", self.handle_start_router).pack(side="left", padx=4)
        self.add_control_button(self.router_controls, "Restart 9Router", self.handle_restart_router).pack(side="left", padx=4)
        self.add_control_button(self.router_controls, "Stop 9Router", self.handle_stop_router).pack(side="left", padx=4)
        self.add_control_button(self.router_controls, "Sync Accounts", self.handle_sync_accounts).pack(side="left", padx=4)

        self.switch_container = tk.Frame(root, bg="#f2f2f2")
        self.switch_container.pack(fill="x", padx=24)
        for name in PRESET_ORDER:
            switch = ConfigSwitch(self.switch_container, name=name, callback=self.handle_switch, rotate_callback=self.handle_rotate)
            switch.pack(fill="x", pady=8)
            self.switches[name] = switch

        self.backups_button = self.add_control_button(root, "Open Backups Folder", self.handle_open_backups_folder, width=22)
        self.backups_button.pack(pady=(18, 0))

        self.reload_state()

    def add_control_button(self, master, text, command, width=14):
        return tk.Button(
            master,
            text=text,
            width=width,
            height=1,
            command=command,
            bg="#d9d9d9",
            fg="#202020",
            relief="flat",
            bd=0,
            font=("TkDefaultFont", 10, "bold"),
            cursor="hand2",
        )

    def centered_geometry(self, width, height):
        self.root.update_idletasks()
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x_pos = int((screen_width - width) / 2)
        y_pos = int((screen_height - height) / 2)
        return f"{width}x{height}+{x_pos}+{y_pos}"

    def reload_state(self):
        state = build_state()
        self.active_preset = state["active_preset"]
        self.active_label.configure(text=f"ACTIVE: {self.active_preset}")

        router = state["router"]
        router_status = "ONLINE" if router["pm2_online"] else "OFFLINE"
        api_status = "API READY" if router["api_ready"] else "API DOWN"
        self.router_label.configure(text=f"9ROUTER: {router_status} · {api_status}")

        password_hint = "Password stored in dashboard settings" if router["has_stored_password"] else f"Dashboard password: {router['initial_password']}"
        self.password_label.configure(text=password_hint if router["require_login"] else "Dashboard login disabled")

        for preset_state in state["presets"]:
            self.switches[preset_state["name"]].set_state(preset_state)

    def show_command_result(self, title, result):
        self.reload_state()
        if result["ok"]:
            messagebox.showinfo(title, result["message"])
        else:
            messagebox.showerror(title, result["message"])

    def handle_start_router(self):
        self.show_command_result("9Router", start_router())

    def handle_restart_router(self):
        self.show_command_result("9Router", restart_router())

    def handle_stop_router(self):
        self.show_command_result("9Router", stop_router())

    def handle_sync_accounts(self):
        self.show_command_result("Account Sync", sync_accounts_to_router())

    def handle_rotate(self, preset_name):
        new_acc = rotate_account(preset_name)
        self.reload_state()
        if new_acc:
            messagebox.showinfo("Account Rotated", f"Switched to account: {new_acc}")
        else:
            messagebox.showwarning("Rotation Failed", "No other accounts found or rotation failed.")

    def handle_switch(self, preset_name):
        try:
            result = switch_to_preset(preset_name)
            self.reload_state()
            messagebox.showinfo("Switch Complete", result["message"])
        except Exception as exc:
            messagebox.showerror("Switch Failed", str(exc))

    def handle_open_backups_folder(self):
        import subprocess
        from pathlib import Path

        backups_dir = Path.home() / ".claude" / "backups"
        backups_dir.mkdir(parents=True, exist_ok=True)
        subprocess.run(["xdg-open", str(backups_dir)], check=False)


def main():
    root = tk.Tk()
    ClaudeConfigSwitcherApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
