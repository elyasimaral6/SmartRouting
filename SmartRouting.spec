# -*- mode: python ; coding: utf-8 -*-

from PyInstaller.utils.hooks import collect_all
from PyInstaller.utils.hooks import collect_data_files
import os
wx_datas = collect_data_files('wx')
# OSMnx
osmnx_datas, osmnx_binaries, osmnx_hidden = collect_all('osmnx')


a = Analysis(
    ['main.py'],
    pathex=[],

    binaries=osmnx_binaries,


    # tehran.graphml را دستی کنار exe قرار می‌دهیم
   datas=[
    (os.path.join(SPECPATH, 'assets'), 'assets'),
    (os.path.join(SPECPATH, 'data', 'tehran.graphml'), 'data'),
] + wx_datas + osmnx_datas,

    hiddenimports=[
        # Core
        'networkx',
        'folium',
        'folium.plugins',
        'branca',

        # GUI
        'wx',
        'wx.html2',

        # Project
        'routing_engine',
        'locations',
        'analytics',

        # AI
        'ai.environment',
        'ai.q_learning',
        'ai.traffic',
        'ai.reward',
        'ai.memory',
        'ai.config',

    ] + osmnx_hidden,

    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],

    excludes=[
        'scipy',
        'sklearn',
    ],

    noarchive=False,
)


pyz = PYZ(
    a.pure
)


exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='SmartRouting',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    icon='icon.ico'
)


coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    name='SmartRouting'
)