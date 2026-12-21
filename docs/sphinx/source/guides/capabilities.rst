Optional capabilities
=====================

Every capability is declarative and lives in ``[tool.pyseed]``:

Cython source scope
-------------------

Add files or globs under ``src/`` to ``[tool.pyseed.cython].scope``. Matched
modules are compiled, removed from the wheel as text sources, and the wheel
becomes platform-specific. A non-empty scope disables sdist publication by
default. This raises reverse-engineering cost; it is not cryptographic
encryption.

Foreign extensions and stubs
----------------------------

Declare C, C++, Cython, or Fortran extensions in
``[tool.pyseed.foreign].extensions`` with sources and a matching ``.pyi``
stub (``stub == src/<module path>.pyi``). The template examples live under
``src/<import_name>/_native/`` and use modules ``pkg._native._native_c`` and
``pkg._native._fast``. Pure ``.py`` + ``.pyx`` projects use
``language = "cython"`` here; nested pure ``.pyx`` modules are supported by the
capability matrix. The build produces platform wheels and ``gates.py stubs``
runs ``mypy.stubtest`` against installed stubs.

SWIG interop
------------

``[tool.pyseed.interop]`` targets external languages (``csharp``, ``java``,
``lua``, ``ruby``, ``go``) through a C ABI facade. Interop artifacts never
enter the headless wheel; unlisted and assembly targets are rejected.

Release publishing legs
-----------------------

``[tool.pyseed.release]`` splits publishing into two legs: ``github = true``
(mandatory, default) creates the tag and GitHub Release through
semantic-release, while ``pypi = false`` (optional, default) keeps PyPI Trusted
Publishing off. Set ``pypi = true`` explicitly only after configuring a PyPI
Trusted Publisher; the headless wheel is then uploaded by the optional
``publish-pypi`` job. The GitHub Release leg cannot be disabled.

GUI legs
--------

``[tool.pyseed.gui]`` switches desktop (``PySide6-Essentials`` + pyqtgraph;
the package still exposes the ``PySide6`` namespace) and web (Streamlit in
containers) independently. The template ships empty, core-independent skeletons
under ``src/<import_name>/gui/{desktop,web}/``; ``gates.py gui-contract`` rejects
GUI imports of the project package and core imports of ``gui``. When a GUI leg
is enabled its sources are included in the built wheel (so ``pip install
<dist>[desktop]``/``[web]`` exposes the entry point); native installers and the
web container remain separate packaging artifacts. Desktop bundles
use PyInstaller's dependency analysis (no ``--collect-all PySide6``) in onedir
mode, include ``PySide6-Essentials``/``shiboken6``/``pyqtgraph`` licenses and
the GNU LGPL-3.0/GPL-3.0 texts under ``licenses/``, and keep Qt shared libraries
replaceable. Windows MSI uses the ``WixUI_InstallDir`` wizard (license
agreement + install-directory chooser); the macOS DMG embeds a ``productbuild``
PKG wizard (license + destination selection); the Linux deb is intentionally
non-interactive and installs to fixed ``/opt/<app>`` with
``/usr/share/doc/<pkg>/copyright`` (the deb format has no install-location
dialog). GUI packaging runs in the reusable ``gui-package.yml`` workflow when
commit intent includes ``(:art:):`` (or on dispatch): desktop artifacts follow
``[tool.pyseed.release].platforms`` and the web container is built on Linux,
with an optional Podman fifth leg controlled by repository variable
``PYSEED_GUI_PODMAN=true``. ``:art:`` is additive and never runs on PR or blocks
release.

Complete enablement example (replace ``<dist_name>`` and ``<import_name>``):

.. code-block:: text

   [project.optional-dependencies]
   desktop = ["PySide6-Essentials", "pyqtgraph"]
   web = ["streamlit"]

   [project.scripts]
   "<dist_name>-desktop" = "<import_name>.gui.desktop.app:main"
   "<dist_name>-web" = "<import_name>.gui.web.app:main"

   [tool.pyseed.gui]
   desktop = true
   web = true
