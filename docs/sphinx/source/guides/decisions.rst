Architecture decisions
======================

Build backend
-------------

The template uses a small PEP 517 backend in ``.github/misc/build_backend.py``
referenced through ``build-system.backend-path``. Compared with a hatchling hook
or ``meson-python``/``scikit-build-core``, this keeps pure-Python wheels free of
native build dependencies and lets one reader (``.github/misc/meta.py``) drive
``[tool.pyseed.cython]`` scope compilation, foreign C/C++/Cython/Fortran
extensions, platform wheel tags, stubs, editable wheels and the sdist policy.

Pure-Python projects build ``py3-none-any`` wheels with no compiler. Enabling a
Cython scope or foreign extension switches to a platform tag, removes compiled
``.py`` sources from the wheel and exposes Cython as a dynamic build requirement.
Wheel construction is deterministic and never imports the project package.

GUI packaging
-------------

Desktop packaging uses PyInstaller to freeze the ``PySide6-Essentials`` +
pyqtgraph entry point and native platform packagers (``dpkg-deb`` on Linux,
``pkgbuild``/``productbuild`` plus ``hdiutil`` on macOS, WiX on Windows).
``PySide6-Essentials`` avoids the heavyweight Qt Addons and PyInstaller's
built-in hooks replace ``--collect-all PySide6`` so only imported Qt modules and
plugins are bundled; in a local Linux measurement the onedir tree dropped from
about 317 MB to about 152 MB. A Qt binding is still mandatory for pyqtgraph;
splitting PySide6 out to a system-installed runtime would make clean machines
fail with missing-dependency dialogs, so the template keeps a self-contained,
replaceable-shared-library onedir bundle and ships the LGPL/GPL texts, notices,
dependency license metadata and source-offer notice in ``licenses/``.

Installer UX follows what each native format can represent: Windows MSI uses
``WixUI_InstallDir`` (license page + install-directory chooser); macOS DMG
contains a productbuild PKG wizard (license page + destination selection); the
Linux deb is installed non-interactively by dpkg/package managers at fixed
``/opt/<app>`` and carries its license in ``/usr/share/doc/<pkg>/copyright``.
A deb cannot prompt for an arbitrary install path without abandoning the format
(its payload paths are fixed and package managers own installation). Web
packaging renders the Streamlit container template in
``.github/misc/templates/Dockerfile`` from ``pyproject.toml`` and drives either
``docker`` or ``podman`` through one adapter, including a non-root container and
health-check smoke. The template GUI apps are intentionally empty skeletons
independent of the core package, checked by ``gates.py gui-contract``. The
reusable ``gui-package.yml`` workflow is called by the orchestrator on the
additive ``:art:`` intent: desktop legs are derived from
``[tool.pyseed.release].platforms`` (three artifacts by default), web runs on
Linux with Docker (optional Podman fifth leg via ``PYSEED_GUI_PODMAN=true``),
and GUI packaging never runs on PR or blocks release.

Release publishing legs
-----------------------

Release publishing is split into a mandatory GitHub Release leg and an optional
PyPI leg because PyPI Trusted Publishing requires external per-project setup and
many repositories never publish to PyPI. ``[tool.pyseed.release].github = true``
is enforced and always creates the tag and GitHub Release through
semantic-release, while ``pypi = false`` (the default) skips ``publish-pypi``;
consumers explicitly opt in after configuring a Trusted Publisher.

Layout examples
---------------

The template deliberately ships both a subpackage
(``src/<package>/hello/__init__.py`` + ``greeting.py``) and a single module
(``src/<package>/hello_module.py``) so consumers can see both supported
organizations. Both are re-exported lazily through the package umbrella
(``hello_package`` and ``hello_pyseed``). A same-named ``hello.py`` beside
``hello/`` is forbidden because Python resolves the package first and hides
the module.

Documentation and informatics evaluation
----------------------------------------

Sphinx sources are static and never import the implementation package. The
``informatics`` package (0.0.6rc0, import name ``info``) was evaluated and not
adopted as a required dependency: it pulls heavy scientific dependencies, has a
runtime setuptools import gap in its wheel, and its docstring helper still keeps
literals in implementation source. API pages render from the static contract and
``.pyi`` stubs with autodoc, viewcode and linkcode disabled.
