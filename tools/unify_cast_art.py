"""Compatibility registry; the coarse-grid exporter has been retired.

Use export_native_art.py with an explicit source directory instead.
"""
def active_assets():
    from tools.export_native_art import registry
    return registry()

if __name__=='__main__':
    raise SystemExit('Use tools/restore_pixel_cast.py SOURCE_DIRECTORY (native-size export).')
