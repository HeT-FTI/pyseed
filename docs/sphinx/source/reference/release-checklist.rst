Release checklist
=================

Use this checklist before publishing a template release or distributing a
project built from the template. The automated gates in ``gates.py all`` cover
code and contract checks; the items below cover repository settings, external
trusted publishing and artifact signing that cannot live in a unit test.

Template baseline
-----------------

- ``[project].version`` is owned by semantic-release after the first tagged
  release. For a template release, ``[tool.pyseed].scaffold`` and every tag
  fetched by downstream ``scaffold_gate.py`` must point at the same final tree
  as ``.github/project/scaffold.json``. Never leave an older tag with the same
  version number as an updated scaffold snapshot.
- Keep ``[tool.pyseed].is_template = true`` only in the upstream template
  repository. Update ``[project.urls]``, ``template_repository``, README badges
  and project metadata before publishing a renamed or migrated template.
- Refresh hashes with ``python .github/misc/scaffold_gate.py --pin`` after any
  intentional template-surface change, then run
  ``python .github/misc/gates.py scaffold`` and ``selfcheck``.
- When migrating a temporary repository into the formal template repository,
  create a clean history or a clean final tag for the release snapshot; do not
  carry stale release tags from the scratch repository.

GitHub repository setup
-----------------------

- Enable **Template repository** in the repository settings so new projects can
  use **Use this template**.
- Apply the main branch ruleset with
  ``bash .github/misc/apply-main-rules.sh`` (inspect first with ``--dry-run``)
  and allow the release automation to push release commits and tags.
- Set repository Actions permissions so the orchestrator and reusable workflows
  can request the permissions they declare (``contents: write`` and
  ``actions: write`` for template bootstrap, ``id-token: write`` for PyPI
  Trusted Publishing).
- Optional: define the repository variable ``PYSEED_GUI_PODMAN=true`` to enable
  the optional Podman web packaging leg.

PyPI Trusted Publishing
-----------------------

- Configure a PyPI Trusted Publisher for the project with the repository,
  workflow ``semver-release.yml`` and the appropriate environment (if your PyPI
  publisher uses one). No long-lived PyPI token is stored in repository secrets.
- Verify the release commit carries ``(:package:):``, the standing
  ``workflow_triggers.release`` switch is ``true`` and build, tests, docs and
  security checks are green. Semantic-release updates ``pyproject.toml``,
  generates ``CHANGELOG.md``, creates the tag and GitHub Release, and the
  publish job uploads the headless distribution.
- Never hand-edit ``CHANGELOG.md`` or push release tags manually.

Bootstrap verification
----------------------

- Template bootstrap commits the renamed project and then dispatches an
  explicit ``ci-orchestrator.yml`` verification run with simulated build, test,
  docs, security and GUI intents (a push made with ``GITHUB_TOKEN`` does not
  trigger a new workflow run by itself).
- If the dispatch is unavailable in a restricted repository, manually run
  ``ci-orchestrator.yml`` via ``workflow_dispatch`` and confirm the dashboard is
  green before treating the new project as initialized.

Desktop signing and notarization
--------------------------------

The template produces unsigned development packages by default. Public
distribution requires certificates owned by the distributing project; never
commit certificates or private keys.

- **Windows MSI**: Authenticode-sign the packaged executable and MSI with
  ``signtool`` and a trusted timestamp server.
- **macOS DMG/PKG**: sign the ``.app`` and ``.pkg`` with a Developer ID
  certificate, submit with ``xcrun notarytool submit --wait``, staple the
  ticket with ``xcrun stapler staple``, and verify with ``spctl``/``codesign``.
- **Linux deb**: the deb payload installs at a fixed ``/opt/<app>`` path and
  carries ``/usr/share/doc/<pkg>/copyright``; sign repository metadata and
  checksums when distributing through an apt repository.
- **Web container**: pin the base image digest and record/sign the published
  image digest when publishing to a registry.
- Pin packaging tool chains (PyInstaller, WiX, base images) in the consuming
  project when reproducible signed artifacts are required.
- Validate desktop artifacts on a clean machine or clean container, not only in
  the build runner. The Linux deb declares its Qt/X11 runtime dependencies in
  ``Depends``; verify installation with ``apt-get install ./dist/*.deb`` and run
  the installed launcher with ``--smoke``.
