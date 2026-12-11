# -*- mode: python ; coding: utf-8 -*-
"""Especificação PyInstaller para o launcher Windows em modo one-folder."""
from pathlib import Path

from PyInstaller.utils.hooks import collect_all


ROOT = Path(SPECPATH).parent.parent
datas, binaries, hiddenimports = [], [], []

# Os scripts são executados dinamicamente pelo worker; por isso as bibliotecas
# usadas pelo pipeline precisam entrar explicitamente no runtime congelado.
for package in (
    "numpy", "pandas", "pyarrow", "openpyxl", "xlrd", "pyxlsb",
    "python_calamine", "requests", "urllib3",
):
    package_datas, package_binaries, package_hiddenimports = collect_all(package)
    datas += package_datas
    binaries += package_binaries
    hiddenimports += package_hiddenimports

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
