# -*- mode: python ; coding: utf-8 -*-
"""Especificação PyInstaller para o launcher Windows em modo one-folder."""
from pathlib import Path

from PyInstaller.utils.hooks import collect_all
from PyInstaller.utils.hooks.tcl_tk import tcltk_info


# SPECPATH points to the directory containing this spec file (desktop/).
# Its parent is the repository root.
ROOT = Path(SPECPATH).parent
datas, binaries, hiddenimports = [], [], []
datas += [
    (source, str(Path(destination).parent))
    for destination, source, _ in tcltk_info.data_files
]

# Os scripts são executados dinamicamente pelo worker; por isso as bibliotecas
# usadas pelo pipeline precisam entrar explicitamente no runtime congelado.
for package in (
    "numpy", "pandas", "pyarrow", "openpyxl", "xlrd", "pyxlsb",
    "python_calamine", "requests", "urllib3",
):
    package_datas, package_binaries, package_hiddenimports = collect_all(package)
    datas += [
        item for item in package_datas
        if not any(
            part.lower() in {"tests", "test", "testing"}
            for part in Path(item[0]).parts
        )
    ]
    binaries += package_binaries
    hiddenimports += [
        name for name in package_hiddenimports
        if ".tests" not in name and not name.endswith(".conftest")
    ]

analysis = Analysis(
    [str(ROOT / "desktop" / "launcher.py")],
    pathex=[str(ROOT)],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    noarchive=False,
)
pyz = PYZ(analysis.pure)
exe = EXE(
    pyz,
    analysis.scripts,
    [],
    exclude_binaries=True,
    name="PipelineEducacional",
    console=False,
    icon=None,
)
coll = COLLECT(
    exe,
    analysis.binaries,
    analysis.zipfiles,
    analysis.datas,
    strip=False,
    upx=False,
    name="PipelineEducacional",
)
