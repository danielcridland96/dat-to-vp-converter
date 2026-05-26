import shutil
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, ttk


def convert(paths: list[Path], log: tk.Text, btn: tk.Button) -> None:
    log.config(state="normal")
    log.delete("1.0", tk.END)
    btn.config(state="disabled")

    converted = 0
    for src in paths:
        dest = src.with_suffix(".vp")
        try:
            shutil.copy2(src, dest)
            log.insert(tk.END, f"✔  {dest.name}\n")
            converted += 1
        except Exception as e:
            log.insert(tk.END, f"✘  {src.name}: {e}\n")

    summary = f"\nDone — {converted} of {len(paths)} file(s) converted."
    log.insert(tk.END, summary)
    log.config(state="disabled")
    btn.config(state="normal")


def collect_dat_files(path: Path) -> list[Path]:
    if path.is_file():
        return [path] if path.suffix.lower() == ".dat" else []
    return sorted(path.rglob("*.dat"))


def build_ui() -> None:
    root = tk.Tk()
    root.title("DAT → VP Converter")
    root.resizable(False, False)
    root.configure(padx=20, pady=20)

    selected_paths: list[Path] = []

    # --- Path display ---
    path_var = tk.StringVar(value="No file or folder selected")
    path_label = tk.Label(root, textvariable=path_var, anchor="w", width=55,
                          relief="sunken", bg="white", padx=6, pady=4)
    path_label.grid(row=0, column=0, sticky="ew", padx=(0, 8))

    def browse_file():
        paths = filedialog.askopenfilenames(
            title="Select .dat file(s)",
            filetypes=[("DAT files", "*.dat"), ("All files", "*.*")]
        )
        if paths:
            selected_paths.clear()
            selected_paths.extend(Path(p) for p in paths)
            label = selected_paths[0].name if len(selected_paths) == 1 \
                else f"{len(selected_paths)} files selected"
            path_var.set(label)
            convert_btn.config(state="normal")

    def browse_folder():
        folder = filedialog.askdirectory(title="Select folder containing .dat files")
        if folder:
            found = collect_dat_files(Path(folder))
            selected_paths.clear()
            selected_paths.extend(found)
            if found:
                path_var.set(f"{Path(folder).name}  ({len(found)} .dat file(s))")
                convert_btn.config(state="normal")
            else:
                path_var.set("No .dat files found in that folder")
                convert_btn.config(state="disabled")

    # --- Browse buttons ---
    browse_frame = tk.Frame(root)
    browse_frame.grid(row=0, column=1, sticky="e")
    tk.Button(browse_frame, text="File(s)", width=7, command=browse_file).pack(side="left", padx=(0, 4))
    tk.Button(browse_frame, text="Folder", width=7, command=browse_folder).pack(side="left")

    # --- Separator ---
    ttk.Separator(root, orient="horizontal").grid(row=1, column=0, columnspan=2,
                                                   sticky="ew", pady=12)

    # --- Log area ---
    log = tk.Text(root, height=12, width=60, state="disabled",
                  relief="sunken", bg="#f5f5f5", font=("Courier New", 9))
    log.grid(row=2, column=0, columnspan=2, sticky="nsew")

    scrollbar = ttk.Scrollbar(root, command=log.yview)
    scrollbar.grid(row=2, column=2, sticky="ns")
    log.config(yscrollcommand=scrollbar.set)

    # --- Convert button ---
    convert_btn = tk.Button(
        root, text="Convert", width=14, bg="#0066cc", fg="white",
        activebackground="#0052a3", activeforeground="white",
        font=("Segoe UI", 10, "bold"), state="disabled",
        command=lambda: convert(selected_paths, log, convert_btn)
    )
    convert_btn.grid(row=3, column=0, columnspan=3, pady=(12, 0))

    root.mainloop()


if __name__ == "__main__":
    build_ui()
