"""Things rodents drives but does not own: the desktop and the global hotkey.

``desktop.py`` holds the ``Protocol``. Drivers that import a vendor library live in
``adapters/`` only, and import it when first used, so importing rodents needs no display.
"""
