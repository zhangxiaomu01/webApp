"""Call build_appearance(globals()) from build.py after coloring and before saving.
All controllers use Blender native data, mesh shape keys and simple expressions.
No scripts need to run when opening the resulting project.
"""
from pathlib import Path
import sys
__path__=[str(Path(__file__).resolve().parent/'appearance')]

def build_appearance(context):
    original=sys.dont_write_bytecode
    sys.dont_write_bytecode=True
    try:
        from appearance.init import install
        install(context)
    finally:
        sys.dont_write_bytecode=original
