# PyInstaller tarifi: build.ps1 kullanır. Tek klasör (onedir), konsolsuz pencere.
# -*- mode: python ; coding: utf-8 -*-

a = Analysis(
    ["app/main.py"],
    pathex=["app"],
    datas=[("ui/dist", "ui/dist")],
    # Conda ortamı bu DLL'leri .venv/Library/bin'de tutuyor; PyInstaller kendisi bulamıyor.
    # libexpat: XML okuma (pyexpat), ffi: ctypes (pywebview penceresi).
    binaries=[(".venv/Library/bin/libexpat.dll", "."), (".venv/Library/bin/ffi.dll", ".")],
    excludes=["tkinter", "matplotlib", "IPython", "pytest", "openpyxl"],
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="FileConverter",
    icon="assets/icon.ico",
    console=False,
)
coll = COLLECT(exe, a.binaries, a.datas, name="FileConverter")
