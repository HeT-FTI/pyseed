Template lifecycle
==================

A project created from the GitHub template starts with
``[tool.pyseed].is_template = true``. The only event-entry workflow is
``ci-orchestrator.yml``. Its ``decisions`` job (``triggers.py``) computes a
``bootstrap`` decision for the template-created initial push or an explicit
``workflow_dispatch`` override; the reusable ``template-bootstrap.yml`` is then
called as a job inside the same orchestrator run (there is no standalone
bootstrap workflow). Bootstrap reads ``repository.name`` from the native event
payload, runs ``.github/misc/init.py``, materialises the ``.agents/skills`` view
and commits the renamed package. Normal jobs skip while bootstrap runs, and the
unified dashboard reports ``bootstrap`` alongside every other job. Bootstrap is
intentionally lightweight (fcpp-style): it does not install dependencies, run
tests/builds, or automatically dispatch heavy CI. A fresh instance therefore
pays no test/build/security/docs matrix cost at initialization. Full verification
is opt-in and can be started manually via ``ci-orchestrator.yml``'s
``workflow_dispatch`` trigger with ``simulate_messages`` when the instance is
ready (the kkk gold-validation flow runs this explicitly).

Manual initialisation uses the same structured script:

.. code-block:: bash

   python .github/misc/init.py --name demo-pkg --import-name demo_pkg

The script rewrites project-owned files (``pyproject.toml``, ``src/``,
``tests/``, ``README.md``, ``docs/``), updates README links/metadata and
materialises ``.agents/skills``. For a local instance, force-add the generated
view before pushing:

.. code-block:: bash

   git add -A && git add -f .agents/skills

Template-surface files under
``.github/misc``, ``.github/workflows`` and ``.github/skills`` are never
modified, and ``LICENSE``/``NOTICE`` keep their byte-pinned hashes. The
``package_name`` / ``import_name`` overrides are inputs of
``ci-orchestrator.yml``'s ``workflow_dispatch`` trigger and are forwarded to
``metadata-controller.yml`` and ``template-bootstrap.yml``.

Upstream template changes are tracked through the scaffold contract in
``.github/project/scaffold.json`` and ``.github/misc/scaffold_gate.py``.
Any intentional fork of a template-surface file must be declared as a
``tolerated`` entry with a patch and exit condition; undocumented drift and
stale tolerances fail the gate.
