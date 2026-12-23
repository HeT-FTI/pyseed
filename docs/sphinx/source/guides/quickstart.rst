Quickstart
==========

Install the headless package in a tool-neutral environment (``venv + pip``,
``conda``, ``mamba``, or ``uv`` all work; no lockfile is required):

.. code-block:: bash

   python -m venv .venv
   . .venv/bin/activate
   python -m pip install -e ".[dev]"
   python -m build --wheel
   python .github/misc/gates.py all

To build the documentation locally, use Python 3.13+ (the docs extra requires
Sphinx 9.2+ for patched docutils) and install the docs extra first::

   python -m pip install -e ".[docs]"
   python docs/build.py --clean

The default configuration is pure Python, so no compiler is needed and the
built wheel is tagged ``py3-none-any``. The package is a headless library: import
``pyseed`` and access public symbols lazily. ``py.typed`` at the package root
marks the distribution as typed (PEP 561). Run ``gates.py package headless`` for
the clean-venv import/API smoke (``package cli`` is a deprecated alias); the
template no longer ships a default terminal entry point. A project may still
declare its own ``[project.scripts]`` or ``__main__.py`` when needed.

Configuration lives only in ``pyproject.toml``. Do not edit generated
``CHANGELOG.md``; semantic-release owns version bumps and release notes.

Package layout examples
-----------------------

The template ships two intentionally small examples so new contributors can see
both supported organizations:

* ``src/<package>/hello/`` is a **subpackage** with ``__init__.py`` and
  ``greeting.py``; ``hello_package`` is implemented in the sibling module and
  re-exported from ``__init__.py``.
* ``src/<package>/hello_module.py`` is a **single module**; it defines
  ``hello_pyseed``.

Both functions are exposed lazily through the package umbrella (``pyseed.hello_package``
and ``pyseed.hello_pyseed``). These ``hello_*`` symbols are demonstration
examples: replace them with your project's public API when adopting the
template. Do not create a same-named ``hello.py`` beside a
``hello/`` directory: Python resolves the package first, so the module would be
unreachable. Any new directory containing ``.py``/``.pyi`` files must include
``__init__.py`` (the ``gates.py layout`` gate checks this).
