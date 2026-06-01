# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['/run/media/marcoszinga/17065f4d-b4a8-4f89-ab5b-4245cc682882/De Todo/preguntados/preguntados_espacio.py'],
    pathex=[],
    binaries=[],
    datas=[('/run/media/marcoszinga/17065f4d-b4a8-4f89-ab5b-4245cc682882/De Todo/preguntados/imagenes', 'imagenes'), ('/run/media/marcoszinga/17065f4d-b4a8-4f89-ab5b-4245cc682882/De Todo/preguntados/fuentes', 'fuentes'), ('/run/media/marcoszinga/17065f4d-b4a8-4f89-ab5b-4245cc682882/De Todo/preguntados/gif', 'gif'), ('/run/media/marcoszinga/17065f4d-b4a8-4f89-ab5b-4245cc682882/De Todo/preguntados/sonidos_cache', 'sonidos_cache'), ('/run/media/marcoszinga/17065f4d-b4a8-4f89-ab5b-4245cc682882/De Todo/preguntados/preguntas.json', '.')],
    hiddenimports=['pygame', 'PIL', 'PIL.Image', 'edge_tts', 'asyncio', 'hashlib', 'json', 'random', 'math'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='PreguntadosKids',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['\\run\\media\\marcoszinga\\17065f4d-b4a8-4f89-ab5b-4245cc682882\\De Todo\\preguntados\\imagenes\\icono.ico'],
)
