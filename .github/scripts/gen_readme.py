"""Generate README.md for gh-actions.

The input and output tables come from each action's action.yaml. The section grouping, the description
and the example for each action are written by hand in GROUPS, NOTES and EXAMPLES below.

Usage (needs PyYAML):
    python3 .github/scripts/gen_readme.py           # rewrite README.md
    python3 .github/scripts/gen_readme.py --check   # exit 1 if README.md is out of date

When you add an action, add it to GROUPS, NOTES and EXAMPLES, then rerun.
"""
import os
import re
import sys

import yaml

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "README.md")

COLLAPSE_OVER = 12  # wrap input tables longer than this in <details>

GROUPS = [
    ("Checkout and setup", ["checkout", "install-git", "install-zstd", "setup-gradle", "setup-java", "setup-node"]),
    ("Caching", ["cache", "cache-cargo-packages", "cache-go-binaries", "cache-rust-binaries"]),
    ("Artifacts", ["upload-artifact", "download-artifact"]),
    ("Docker", ["docker", "docker-merge-digests"]),
    ("Linting", ["lint-actions", "lint-docker", "lint-go", "lint-helm", "lint-markdown", "lint-shell", "lint-yaml", "terraform-fmt"]),
    ("Rust", ["build-downstream-rust-repo", "enclave-measurements", "rust-cargo-check-licenses", "rust-problem-matchers", "rustsec-audit-check"]),
    ("Test and coverage reports", ["junit-report", "kover-report"]),
    ("Releases and tagging", ["gh-release", "gh-release-downloader", "sentry-release", "short-sha", "tag"]),
    ("Repository automation", ["git-town", "github-issue-labeler", "publish-buf"]),
]

REVIEWDOG_NOTE = (
    "Posts findings as PR review comments through reviewdog. With the default `fail_level: error` the step fails "
    "when reviewdog finds an error-severity issue. Set `fail_level: none` to only comment, for example while a repo "
    "clears existing lint debt."
)

NOTES = {
    "checkout": "Installs git if it is missing, runs [actions/checkout](https://github.com/actions/checkout), then adds the workspace to git's global `safe.directory`, which container jobs need. Submodules are checked out by default.",
    "install-git": "Installs git with apt-get, yum or apk if it isn't already on the path, so `actions/checkout` can do a real clone in minimal containers.",
    "install-zstd": "Installs zstd with apt-get, yum or apk if it isn't already on the path, so `actions/cache` can compress with it in minimal containers.",
    "setup-gradle": "Wraps [gradle/actions/setup-gradle](https://github.com/gradle/actions). See upstream for details on each input.",
    "setup-java": "Wraps [actions/setup-java](https://github.com/actions/setup-java). See upstream for details on each input.",
    "setup-node": "Wraps [actions/setup-node](https://github.com/actions/setup-node). See upstream for details on each input.",
    "cache": "Wraps [actions/cache](https://github.com/actions/cache).",
    "cache-cargo-packages": "Caches the cargo git checkouts and registry under `/opt/cargo`. The cache key is built from `cache_buster`, `additional_keys`, the runner OS and a hash of every `Cargo.toml` and `Cargo.lock`.",
    "cache-go-binaries": "Caches Go build output. The cache key is built from `cache_buster`, `additional_keys`, the runner OS and a hash of the `*.go` files, `go.mod` and `go.sum`.",
    "cache-rust-binaries": "Caches Rust build artifacts. The cache key is built from `cache_buster`, `additional_keys`, the runner OS and a hash of the `*.rs`, `*.proto`, `Cargo.toml`, `*.edl` and `.cargo/config` files.",
    "upload-artifact": "Wraps [actions/upload-artifact](https://github.com/actions/upload-artifact).",
    "download-artifact": "Wraps [actions/download-artifact](https://github.com/actions/download-artifact).",
    "docker": "Builds and optionally pushes an image with docker/metadata-action, docker/setup-buildx-action, docker/login-action and docker/build-push-action. Set `save_digest: 'true'` on each per-platform build to merge them afterwards with [docker-merge-digests](#docker-merge-digests).",
    "docker-merge-digests": "Downloads the digest artifacts saved by [docker](#docker) with `save_digest: 'true'`, then creates and pushes a multi-arch manifest list with the generated tags. Use the same `images` and `digest_artifact_prefix` as the build jobs.",
    "lint-actions": "Runs [actionlint](https://github.com/rhysd/actionlint) on workflow files. " + REVIEWDOG_NOTE,
    "lint-docker": "Runs [hadolint](https://github.com/hadolint/hadolint) on Dockerfiles, excluding `*.dockerignore`. " + REVIEWDOG_NOTE,
    "lint-go": "Runs [golangci-lint](https://golangci-lint.run/). " + REVIEWDOG_NOTE,
    "lint-helm": "Runs `helm lint` with [mobilecoinofficial/gha-k8s-toolbox](https://github.com/mobilecoinofficial/gha-k8s-toolbox).",
    "lint-markdown": "Runs [markdownlint-cli2](https://github.com/DavidAnson/markdownlint-cli2-action).",
    "lint-shell": "Runs [shellcheck](https://www.shellcheck.net/) on shell scripts. " + REVIEWDOG_NOTE,
    "lint-yaml": "Runs [yamllint](https://github.com/adrienverge/yamllint). " + REVIEWDOG_NOTE,
    "terraform-fmt": "Wraps [dflook/terraform-fmt](https://github.com/dflook/terraform-github-actions/tree/main/terraform-fmt).",
    "build-downstream-rust-repo": "Checks out `remote_repo`, points its `submodule_path` submodule at this commit, and runs `build_cmd`. A failed build does not fail the step: it posts a warning comment on the PR instead. With `report_success: 'true'` it also comments when the build passes. Needs `pull-requests: write`.",
    "enclave-measurements": "Prints the MRSIGNER and MRENCLAVE of a signed enclave and sets them as outputs. Run it in the `mobilecoin/rust-sgx-base` image the enclave was built with.",
    "rust-cargo-check-licenses": "Runs [cargo-deny](https://github.com/EmbarkStudios/cargo-deny-action) `check bans licenses sources`, which fails the step. It also runs `check advisories`, which only reports an error annotation and does not fail the step.",
    "rust-problem-matchers": "Adds problem matchers so cargo and rustc errors and warnings show as annotations. Uses [r7kamura/rust-problem-matchers](https://github.com/r7kamura/rust-problem-matchers).",
    "rustsec-audit-check": "Installs cargo-audit and runs [rustsec/audit-check](https://github.com/rustsec/audit-check). Run it in the `mobilecoin/rust-base` image. Needs `checks: write` and `issues: write`.",
    "junit-report": "Wraps [mikepenz/action-junit-report](https://github.com/mikepenz/action-junit-report). See upstream for details on each input.",
    "kover-report": "Wraps [mi-kas/kover-report](https://github.com/mi-kas/kover-report) to comment Kotlin coverage on the PR.",
    "gh-release": "Wraps [softprops/action-gh-release](https://github.com/softprops/action-gh-release).",
    "gh-release-downloader": "Wraps [robinraju/release-downloader](https://github.com/robinraju/release-downloader).",
    "sentry-release": "Wraps [getsentry/action-release](https://github.com/getsentry/action-release). See upstream for details on each input.",
    "short-sha": "Sets the output `short_sha` to `sha-` followed by the first 7 characters of `GITHUB_SHA`, for example `sha-1a2b3c4`. This matches docker/metadata-action's `type=sha` tag.",
    "tag": "Bumps and pushes a semver tag with [anothrNick/github-tag-action](https://github.com/anothrNick/github-tag-action). With `major_only: 'true'` it computes the next major-only tag (`v1`, `v2`, ...) with craig-day/compute-tag instead.",
    "git-town": "Runs [git-town/action](https://github.com/git-town/action) to show the branch stack in PR descriptions, skipping single-branch stacks. Needs `contents: read` and `pull-requests: write`.",
    "github-issue-labeler": "Wraps [github/issue-labeler](https://github.com/github/issue-labeler) to label issues and PRs by matching their content against a regex config file.",
    "publish-buf": "Installs buf and pushes the protos at `path` to [buf.build](https://buf.build).",
}

# Examples kept from the previous README are reused verbatim.
EXAMPLES = {
    "checkout": """steps:
- name: Checkout
  uses: mobilecoinofficial/gh-actions/checkout@v0""",
    "install-git": """steps:
- name: Install git
  uses: mobilecoinofficial/gh-actions/install-git@v0
- name: Checkout
  uses: mobilecoinofficial/gh-actions/checkout@v0""",
    "install-zstd": """steps:
- name: Install zstd
  uses: mobilecoinofficial/gh-actions/install-zstd@v0""",
    "setup-gradle": """steps:
- name: Set up Gradle
  uses: mobilecoinofficial/gh-actions/setup-gradle@v0""",
    "setup-java": """steps:
- name: Set up Java
  uses: mobilecoinofficial/gh-actions/setup-java@v0
  with:
    distribution: temurin
    java-version: '21'""",
    "setup-node": """steps:
- name: Set up Node
  uses: mobilecoinofficial/gh-actions/setup-node@v0
  with:
    node-version-file: .nvmrc
    cache: npm""",
    "cache": """steps:
- name: Cache
  uses: mobilecoinofficial/gh-actions/cache@v0
  with:
    path: ~/.cache/example
    key: example-${{ hashFiles('**/lockfile') }}""",
    "cache-cargo-packages": """steps:
- name: Cache cargo packages
  if: "! steps.rust_artifact_cache.outputs.cache-hit"
  uses: mobilecoinofficial/gh-actions/cache-cargo-packages@v0
  with:
    cache_buster: ${{ vars.CACHE_BUSTER }}
    additional_keys: ${{ matrix.network.chain_id }}""",
    "cache-go-binaries": """steps:
- name: Cache go build binaries
  id: go_artifact_cache
  uses: mobilecoinofficial/gh-actions/cache-go-binaries@v0
  with:
    cache_buster: ${{ vars.CACHE_BUSTER }}""",
    "cache-rust-binaries": """steps:
- name: Cache rust build binaries
  id: rust_artifact_cache
  uses: mobilecoinofficial/gh-actions/cache-rust-binaries@v0
  with:
    cache_buster: ${{ vars.CACHE_BUSTER }}
    additional_keys: ${{ matrix.network.chain_id }}""",
    "upload-artifact": """steps:
- name: Upload build output
  uses: mobilecoinofficial/gh-actions/upload-artifact@v0
  with:
    name: build-output
    path: dist/""",
    "download-artifact": """steps:
- name: Download build output
  uses: mobilecoinofficial/gh-actions/download-artifact@v0
  with:
    name: build-output
    path: dist/""",
    "docker": """- name: Docker
  uses: mobilecoinofficial/gh-actions/docker@v0
  with:
    flavor: latest=true
    images: ${{ env.DOCKER_ORG }}/${{ env.REPO }}
    tags: |
      type=ref,event=branch
      type=semver,pattern=v{{version}}
      type=sha
    dockerfile: .internal-ci/docker/Dockerfile.${{ env.REPO }}""",
    "docker-merge-digests": """jobs:
  build:
    strategy:
      matrix:
        runner: [mco-dev-small-x64, mco-dev-small-arm64]
    runs-on: ${{ matrix.runner }}
    steps:
    - name: Checkout
      uses: mobilecoinofficial/gh-actions/checkout@v0
    - name: Docker
      uses: mobilecoinofficial/gh-actions/docker@v0
      with:
        images: ${{ env.DOCKER_ORG }}/${{ env.REPO }}
        dockerfile: Dockerfile
        save_digest: 'true'
        username: ${{ secrets.DOCKERHUB_USERNAME }}
        password: ${{ secrets.DOCKERHUB_TOKEN }}

  merge:
    needs: build
    runs-on: mco-dev-small-x64
    steps:
    - name: Merge digests
      uses: mobilecoinofficial/gh-actions/docker-merge-digests@v0
      with:
        images: ${{ env.DOCKER_ORG }}/${{ env.REPO }}
        tags: |
          type=ref,event=branch
          type=sha
        username: ${{ secrets.DOCKERHUB_USERNAME }}
        password: ${{ secrets.DOCKERHUB_TOKEN }}""",
    "lint-actions": """jobs:
  lint-actions:
    runs-on: mco-dev-small-x64
    permissions:
      contents: read
      pull-requests: write
    steps:
    - name: Lint GitHub Actions
      uses: mobilecoinofficial/gh-actions/lint-actions@v0
      with:
        fail_level: error""",
    "lint-docker": """steps:
- name: Lint Dockerfiles
  uses: mobilecoinofficial/gh-actions/lint-docker@v0""",
    "lint-go": """steps:
- name: Lint Go
  uses: mobilecoinofficial/gh-actions/lint-go@v0""",
    "lint-helm": """steps:
- name: Lint Helm
  uses: mobilecoinofficial/gh-actions/lint-helm@v0""",
    "lint-markdown": """steps:
- name: Lint Markdown
  uses: mobilecoinofficial/gh-actions/lint-markdown@v0
  with:
    globs: |
      **/*.md
      !node_modules""",
    "lint-shell": """steps:
- name: Lint shell scripts
  uses: mobilecoinofficial/gh-actions/lint-shell@v0""",
    "lint-yaml": """steps:
- name: Lint YAML
  uses: mobilecoinofficial/gh-actions/lint-yaml@v0
  with:
    fail_level: none  # comment only, don't fail the build""",
    "terraform-fmt": """steps:
- name: terraform fmt
  uses: mobilecoinofficial/gh-actions/terraform-fmt@v0
  with:
    path: terraform/""",
    "build-downstream-rust-repo": """jobs:
  android-bindings:
    runs-on: mcf-dev-large-x64
    container: mobilecoin/builder-install:v0.0.32
    permissions:
      pull-requests: write
    steps:
    - name: Check that android-bindings still builds
      uses: mobilecoinofficial/gh-actions/build-downstream-rust-repo@v0
      with:
        remote_repo: mobilecoinofficial/android-bindings
        submodule_path: mobilecoin""",
    "enclave-measurements": """steps:
- name: Get enclave measurements
  id: measurements
  uses: mobilecoinofficial/gh-actions/enclave-measurements@v0
  with:
    enclave_so_path: build/libenclave.signed.so
- run: echo "MRENCLAVE ${{ steps.measurements.outputs.mrenclave }}\"""",
    "rust-cargo-check-licenses": """steps:
- name: Check Rust licenses
  uses: mobilecoinofficial/gh-actions/rust-cargo-check-licenses@v0""",
    "rust-problem-matchers": """steps:
- name: Rust problem matchers
  uses: mobilecoinofficial/gh-actions/rust-problem-matchers@v0
- run: cargo build""",
    "rustsec-audit-check": """jobs:
  audit:
    runs-on: mco-dev-small-x64
    container: mobilecoin/rust-base:latest
    permissions:
      contents: read
      checks: write
      issues: write
    steps:
    - name: Audit Rust dependencies
      uses: mobilecoinofficial/gh-actions/rustsec-audit-check@v0
      with:
        github_token: ${{ secrets.GITHUB_TOKEN }}""",
    "junit-report": """steps:
- name: Publish test report
  if: always()
  uses: mobilecoinofficial/gh-actions/junit-report@v0
  with:
    report_paths: '**/build/test-results/**/TEST-*.xml'""",
    "kover-report": """steps:
- name: Coverage report
  uses: mobilecoinofficial/gh-actions/kover-report@v0
  with:
    path: build/reports/kover/report.xml
    title: Code coverage
    update-comment: 'true'""",
    "gh-release": """steps:
- name: Create release
  uses: mobilecoinofficial/gh-actions/gh-release@v0
  with:
    generate_release_notes: true
    files: dist/*""",
    "gh-release-downloader": """steps:
- name: Download release asset
  uses: mobilecoinofficial/gh-actions/gh-release-downloader@v0
  with:
    repository: mobilecoinofficial/example
    tag: v1.2.3
    fileName: '*.tar.gz'
    out-file-path: downloads""",
    "sentry-release": """steps:
- name: Sentry release
  uses: mobilecoinofficial/gh-actions/sentry-release@v0
  with:
    sentry_auth_token: ${{ secrets.SENTRY_AUTH_TOKEN }}
    sentry_org: example-org
    sentry_project: example-project
    environment: production""",
    "short-sha": """steps:
- name: Short SHA
  id: short_sha
  uses: mobilecoinofficial/gh-actions/short-sha@v0
- run: echo "${{ steps.short_sha.outputs.short_sha }}\"""",
    "tag": """steps:
- name: Bump tag
  uses: mobilecoinofficial/gh-actions/tag@v0
  with:
    github_token: ${{ secrets.GITHUB_TOKEN }}
    default_bump: minor""",
    "git-town": """jobs:
  git-town:
    runs-on: mco-dev-small-x64
    permissions:
      contents: read
      pull-requests: write
    steps:
    - name: git-town
      uses: mobilecoinofficial/gh-actions/git-town@v0""",
    "github-issue-labeler": """steps:
- name: Label
  uses: mobilecoinofficial/gh-actions/github-issue-labeler@v0
  with:
    github-token: ${{ secrets.GITHUB_TOKEN }}""",
    "publish-buf": """steps:
- name: Publish protos
  uses: mobilecoinofficial/gh-actions/publish-buf@v0
  with:
    buf_token: ${{ secrets.BUF_TOKEN }}
    path: proto""",
}


def cell(text):
    if text is None:
        return ""
    s = str(text).strip()
    if s == "true. false or recursive":
        s = "`true`, `false` or `recursive`"
    s = escape_prose(s)
    return s.replace("|", "\\|").replace("\n", " ")


VAR = r"(?:\$\{[^}]*\}|\$[A-Za-z_]\w*)"
VAR_RUN = re.compile(VAR + r"(?:[-_./]?" + VAR + r")*")


def escape_prose(s):
    """Make description text outside code spans safe to render.

    - Escape < and > so placeholders like <owner>/<repo> aren't read as HTML tags.
    - Put $VAR / ${var} in code spans so markdown math renderers (KaTeX) leave them alone.
    """
    parts = s.split("`")
    for i in range(0, len(parts), 2):  # even parts are outside existing code spans
        text = parts[i].replace("<", "&lt;").replace(">", "&gt;")
        parts[i] = VAR_RUN.sub(lambda m: "`" + m.group(0) + "`", text)
    return "`".join(parts)


def default_cell(v):
    if v is None:
        return ""
    s = str(v)
    if s == "\n":
        return "newline"
    if s.endswith("\n"):
        s = s[:-1]
    if s == "":
        return ""
    parts = s.split("\n")
    return "<br>".join("`" + p.replace("|", "\\|") + "`" for p in parts)


def load(d):
    for name in ("action.yaml", "action.yml"):
        p = os.path.join(ROOT, d, name)
        if os.path.exists(p):
            with open(p) as f:
                return yaml.safe_load(f)
    raise SystemExit(f"no action file in {d}")


def section(d):
    for table in ("NOTES", "EXAMPLES"):
        if d not in globals()[table]:
            raise SystemExit(f"{d}: add an entry to {table} in {__file__}")
    a = load(d)
    out = [f"### {d}", "", NOTES[d], ""]
    inputs = a.get("inputs") or {}
    outputs = a.get("outputs") or {}
    if inputs:
        rows = ["| Input | Required | Default | Description |", "| --- | --- | --- | --- |"]
        for k, v in inputs.items():
            v = v or {}
            req = "yes" if v.get("required") in (True, "true") else "no"
            rows.append(f"| `{k}` | {req} | {default_cell(v.get('default'))} | {cell(v.get('description'))} |")
        if len(inputs) > COLLAPSE_OVER:
            out += [f"<details><summary>Inputs ({len(inputs)})</summary>", ""] + rows + ["", "</details>", ""]
        else:
            out += ["Inputs:", ""] + rows + [""]
    else:
        out += ["No inputs.", ""]
    if outputs:
        out += ["Outputs:", "", "| Output | Description |", "| --- | --- |"]
        for k, v in outputs.items():
            out.append(f"| `{k}` | {cell((v or {}).get('description'))} |")
        out.append("")
    out += ["Example:", "", "```yaml", EXAMPLES[d], "```", ""]
    return out


def main():
    dirs = sorted(
        x for x in os.listdir(ROOT)
        if os.path.isdir(os.path.join(ROOT, x)) and not x.startswith(".")
    )
    grouped = [d for _, ds in GROUPS for d in ds]
    missing = set(dirs) - set(grouped)
    extra = set(grouped) - set(dirs)
    if missing or extra:
        raise SystemExit(
            f"GROUPS is out of step with the action folders. "
            f"Add to GROUPS: {sorted(missing)}. Remove from GROUPS: {sorted(extra)}."
        )

    SELF_CHECKOUT = [
        d for d in grouped
        if d != "checkout"
        and any(
            "gh-actions/checkout@v0" in (s.get("uses") or "")
            for s in load(d).get("runs", {}).get("steps", [])
        )
    ]
    lines = [
        "# gh-actions",
        "",
        "MobileCoin customized GitHub Actions. Each folder is a composite action. Reference it as",
        "`mobilecoinofficial/gh-actions/<action>@v0`.",
        "",
        "These actions check out the repository themselves, so they don't need a separate checkout step:",
        ", ".join(f"[{d}](#{d})" for d in SELF_CHECKOUT) + ".",
        "",
        "## Contribute",
        "",
        "- Add composite actions in subfolders.",
        "- Note: will need to wire up builds for dockerfiles if added.",
        "- Document the action in this README: add it to `GROUPS`, `NOTES` and `EXAMPLES` in",
        "  [.github/scripts/gen_readme.py](.github/scripts/gen_readme.py), then run",
        "  `python3 .github/scripts/gen_readme.py`. The input and output tables come from each `action.yaml`.",
        "  Don't edit this README by hand; the script overwrites it.",
        "",
        "## Actions",
        "",
    ]
    for title, ds in GROUPS:
        anchor = title.lower().replace(" ", "-")
        lines.append(f"- [{title}](#{anchor}): " + ", ".join(f"[{d}](#{d})" for d in ds))
    lines.append("")
    for title, ds in GROUPS:
        lines += [f"## {title}", ""]
        for d in ds:
            lines += section(d)
    while lines[-1] == "":
        lines.pop()
    text = "\n".join(lines) + "\n"

    if "--check" in sys.argv[1:]:
        with open(OUT) as f:
            if f.read() != text:
                raise SystemExit("README.md is out of date: run python3 .github/scripts/gen_readme.py")
        print("README.md is up to date")
        return
    with open(OUT, "w") as f:
        f.write(text)


if __name__ == "__main__":
    main()
