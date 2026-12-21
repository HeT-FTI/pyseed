Configuration reference
=======================

``pyproject.toml`` is the single consumer-facing configuration entry. Its
standard PEP 621 fields are validated together with ``[tool.pyseed]`` by
``.github/misc/meta.py``; an invalid combination exits with status 2.

Key tables
----------

``[tool.pyseed]``
   ``schema`` (must be 1), ``is_template``, ``import_name``, ``scaffold``,
   and ``template_repository``.

``[tool.pyseed.coverage]``
   ``all`` floor in ``[0, 100]`` evaluated from hit/found line counts;
   optional ``core_scopes``.

``[tool.pyseed.imports]``
   Umbrella load guard: ``budget_ms`` (median ``import <package>`` budget) and
   ``forbidden`` (top-level modules that must not be imported eagerly, by default
   ``PySide6``, ``pyqtgraph`` and ``streamlit``). Verified by
   ``gates.py imports`` together with the lazy ``__all__``/``_LAZY`` contract.

``[tool.pyseed.cython]``
   ``scope`` list of ``src/`` files or globs; empty disables compilation.

``[tool.pyseed.foreign]``
   ``extensions`` entries with ``module``, ``language``, ``sources``,
   optional ``headers``, and required ``stub``. Stubs must be placed at
   ``src/<module path>.pyi``; pure ``.py`` + ``.pyx`` uses
   ``language = "cython"`` here rather than ``cython.scope``.

``[tool.pyseed.interop]``
   ``backend = "swig"`` and ``targets`` (``csharp``, ``java``, ``lua``,
   ``ruby``, ``go``).

``[tool.pyseed.gui]``
   Independent booleans ``desktop`` and ``web`` (both false by default). When
   enabled they require matching optional extras and ``[project.scripts]``
   entry points (desktop uses ``PySide6-Essentials`` + ``pyqtgraph``); enabled
   GUI sources are included in the wheel while desktop installers and the web
   container remain separate artifacts. GUI sources must remain independent of
   the package core. Desktop packaging also bundles the project/license notices
   and installer wizard resources. See ``guides/capabilities.rst`` for a complete
   copy-paste enablement example.

``[tool.pyseed.release]``
   ``platforms`` subset of ``linux``, ``windows``, ``macos``: drives the
   headless wheel matrix and the ``:art:`` desktop package matrix; the web
   container is always built on Linux. ``github`` (mandatory, default ``true``)
   is the GitHub Release publishing leg and cannot be disabled. ``pypi``
   (optional, default ``false``) is the PyPI Trusted Publishing leg; the
   ``publish-pypi`` job runs only when it is explicitly set to ``true``.

``[tool.pyseed.workflow_triggers]``
   Standing permissions for ``build``, ``tests``, ``docs``, ``security_scan``,
   ``release``, and ``gui_package``; commit emoji provide intent. Valid
   canonical emoji, single-token header scopes and automation scopes are defined
   in ``.github/misc/gitmoji.json`` and documented in the shared gitmoji skill.
