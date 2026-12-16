# gh-actions

MobileCoin customized GitHub Actions. Each folder is a composite action. Reference it as
`mobilecoinofficial/gh-actions/<action>@v0`.

These actions check out the repository themselves, so they don't need a separate checkout step:
[lint-actions](#lint-actions), [lint-docker](#lint-docker), [lint-go](#lint-go), [lint-helm](#lint-helm), [lint-markdown](#lint-markdown), [lint-shell](#lint-shell), [lint-yaml](#lint-yaml), [terraform-fmt](#terraform-fmt), [build-downstream-rust-repo](#build-downstream-rust-repo), [rust-cargo-check-licenses](#rust-cargo-check-licenses), [rustsec-audit-check](#rustsec-audit-check), [tag](#tag), [git-town](#git-town), [publish-buf](#publish-buf).

## Contribute

- Add composite actions in subfolders.
- Note: will need to wire up builds for dockerfiles if added.
- Document the action in this README: add it to `GROUPS`, `NOTES` and `EXAMPLES` in
  [.github/scripts/gen_readme.py](.github/scripts/gen_readme.py), then run
  `python3 .github/scripts/gen_readme.py`. The input and output tables come from each `action.yaml`.
  Don't edit this README by hand; the script overwrites it.

## Actions

- [Checkout and setup](#checkout-and-setup): [checkout](#checkout), [install-git](#install-git), [install-zstd](#install-zstd), [setup-gradle](#setup-gradle), [setup-java](#setup-java), [setup-node](#setup-node)
- [Caching](#caching): [cache](#cache), [cache-cargo-packages](#cache-cargo-packages), [cache-go-binaries](#cache-go-binaries), [cache-rust-binaries](#cache-rust-binaries)
- [Artifacts](#artifacts): [upload-artifact](#upload-artifact), [download-artifact](#download-artifact)
- [Docker](#docker): [docker](#docker), [docker-merge-digests](#docker-merge-digests)
- [Linting](#linting): [lint-actions](#lint-actions), [lint-docker](#lint-docker), [lint-go](#lint-go), [lint-helm](#lint-helm), [lint-markdown](#lint-markdown), [lint-shell](#lint-shell), [lint-yaml](#lint-yaml), [terraform-fmt](#terraform-fmt)
- [Rust](#rust): [build-downstream-rust-repo](#build-downstream-rust-repo), [enclave-measurements](#enclave-measurements), [rust-cargo-check-licenses](#rust-cargo-check-licenses), [rust-problem-matchers](#rust-problem-matchers), [rustsec-audit-check](#rustsec-audit-check)
- [Test and coverage reports](#test-and-coverage-reports): [junit-report](#junit-report), [kover-report](#kover-report)
- [Releases and tagging](#releases-and-tagging): [gh-release](#gh-release), [gh-release-downloader](#gh-release-downloader), [sentry-release](#sentry-release), [short-sha](#short-sha), [tag](#tag)
- [Repository automation](#repository-automation): [git-town](#git-town), [github-issue-labeler](#github-issue-labeler), [publish-buf](#publish-buf)

## Checkout and setup

### checkout

Installs git if it is missing, runs [actions/checkout](https://github.com/actions/checkout), then adds the workspace to git's global `safe.directory`, which container jobs need. Submodules are checked out by default.

Inputs:

| Input | Required | Default | Description |
| --- | --- | --- | --- |
| `token` | no | `${{ github.token }}` | GitHub actions token |
| `path` | no |  | Path under workspace to clone repo to. |
| `repository` | no | `${{ github.repository }}` | Repository name with owner if not current. |
| `ref` | no |  | The branch, tag or SHA to checkout, if not current. |
| `submodules` | no | `true` | `true`, `false` or `recursive` |
| `lfs` | no | `false` | true or false |

Example:

```yaml
steps:
- name: Checkout
  uses: mobilecoinofficial/gh-actions/checkout@v0
```

### install-git

Installs git with apt-get, yum or apk if it isn't already on the path, so `actions/checkout` can do a real clone in minimal containers.

No inputs.

Example:

```yaml
steps:
- name: Install git
  uses: mobilecoinofficial/gh-actions/install-git@v0
- name: Checkout
  uses: mobilecoinofficial/gh-actions/checkout@v0
```

### install-zstd

Installs zstd with apt-get, yum or apk if it isn't already on the path, so `actions/cache` can compress with it in minimal containers.

No inputs.

Example:

```yaml
steps:
- name: Install zstd
  uses: mobilecoinofficial/gh-actions/install-zstd@v0
```

### setup-gradle

Wraps [gradle/actions/setup-gradle](https://github.com/gradle/actions). See upstream for details on each input.

<details><summary>Inputs (39)</summary>

| Input | Required | Default | Description |
| --- | --- | --- | --- |
| `gradle-version` | no |  | Gradle version to use. If specified, this Gradle version will be downloaded, added to the PATH and used for invoking Gradle. If not provided, it is assumed that the project uses the Gradle Wrapper. |
| `cache-disabled` | no | `false` | When 'true', all caching is disabled. No entries will be written to or read from the cache. |
| `cache-read-only` | no | `${{ github.event.repository != null && github.ref_name != github.event.repository.default_branch }}` | When 'true', existing entries will be read from the cache but no entries will be written. By default this value is 'false' for workflows on the GitHub default branch and 'true' for workflows on other branches. |
| `cache-write-only` | no | `false` | When 'true', entries will not be restored from the cache but will be saved at the end of the Job. Setting this to 'true' implies cache-read-only will be 'false'. |
| `cache-overwrite-existing` | no | `false` | When 'true', a pre-existing Gradle User Home will not prevent the cache from being restored. |
| `cache-encryption-key` | no |  | A base64 encoded AES key used to encrypt the configuration-cache data. The key is exported as 'GRADLE_ENCRYPTION_KEY' for later steps. A suitable key can be generated with `openssl rand -base64 16`. Configuration-cache data will not be saved/restored without an encryption key being provided. |
| `cache-cleanup` | no | `on-success` | Specifies if the action should attempt to remove any stale/unused entries from the Gradle User Home prior to saving to the GitHub Actions cache. By default ('on-success'), cleanup is performed when all Gradle builds succeed for the Job. This behaviour can be disabled ('never'), or configured to always run irrespective of the build outcome ('always'). Valid values are 'never', 'on-success' and 'always'. |
| `gradle-home-cache-includes` | no | `caches`<br>`notifications` | Paths within Gradle User Home to cache. |
| `gradle-home-cache-excludes` | no |  | Paths within Gradle User Home to exclude from cache. |
| `add-job-summary` | no | `always` | Specifies when a Job Summary should be inluded in the action results. Valid values are 'never', 'always' (default), and 'on-failure'. |
| `add-job-summary-as-pr-comment` | no | `never` | Specifies when each Job Summary should be added as a PR comment. Valid values are 'never' (default), 'always', and 'on-failure'. No action will be taken if the workflow was not triggered from a pull request. |
| `dependency-graph` | no | `disabled` | Specifies if a GitHub dependency snapshot should be generated for each Gradle build, and if so, how. Valid values are 'disabled' (default), 'generate', 'generate-and-submit', 'generate-submit-and-upload', 'generate-and-upload', and 'download-and-submit'. |
| `dependency-graph-report-dir` | no | `dependency-graph-reports` | Specifies where the dependency graph report will be generated. Paths can relative or absolute. Relative paths are resolved relative to the workspace directory. |
| `dependency-graph-continue-on-failure` | no | `true` | When 'false' a failure to generate or submit a dependency graph will fail the Step or Job. When 'true' a warning will be emitted but no failure will result. |
| `dependency-graph-exclude-projects` | no |  | Gradle projects that should be excluded from dependency graph (regular expression). When set, any matching project will be excluded. |
| `dependency-graph-include-projects` | no |  | Gradle projects that should be included in dependency graph (regular expression). When set, only matching projects will be included. |
| `dependency-graph-exclude-configurations` | no |  | Gradle configurations that should be included in dependency graph (regular expression). When set, any matching configurations will be excluded. |
| `dependency-graph-include-configurations` | no |  | Gradle configurations that should be included in dependency graph (regular expression). When set, only matching configurations will be included. |
| `artifact-retention-days` | no |  | Specifies the number of days to retain any artifacts generated by the action. If not set, the default retention settings for the repository will apply. |
| `build-scan-publish` | no | `false` | Set to 'true' to automatically publish build results as a Build Scan on scans.gradle.com. For publication to succeed without user input, you must also provide values for `build-scan-terms-of-use-url` and 'build-scan-terms-of-use-agree'. |
| `build-scan-terms-of-use-url` | no |  | The URL to the Build Scan® terms of use. This input must be set to 'https://gradle.com/terms-of-service' or 'https://gradle.com/help/legal-terms-of-use'. |
| `build-scan-terms-of-use-agree` | no |  | Indicate that you agree to the Build Scan® terms of use. This input value must be "yes". |
| `develocity-access-key` | no |  | Develocity access key. Should be set to a secret containing the Develocity Access key. |
| `develocity-token-expiry` | no |  | The Develocity short-lived access tokens expiry in hours. Default is 2 hours. |
| `develocity-injection-enabled` | no |  | Enables Develocity injection. |
| `develocity-url` | no |  | The URL for the Develocity server. |
| `develocity-allow-untrusted-server` | no |  | Allow communication with an untrusted server; set to _true_ if your Develocity instance is using a self-signed. |
| `develocity-capture-file-fingerprints` | no |  | Enables capturing the paths and content hashes of each individual input file. |
| `develocity-enforce-url` | no |  | Enforce the configured Develocity URL over a URL configured in the project's build; set to _true_ to enforce publication of build scans to the configured Develocity URL. |
| `develocity-plugin-version` | no |  | The version of the Develocity Gradle plugin to apply. |
| `develocity-ccud-plugin-version` | no |  | The version of the Common Custom User Data Gradle plugin to apply, if any. |
| `gradle-plugin-repository-url` | no |  | The URL of the repository to use when resolving the Develocity and CCUD plugins; the Gradle Plugin Portal is used by default. |
| `gradle-plugin-repository-username` | no |  | The username for the repository URL to use when resolving the Develocity and CCUD. |
| `gradle-plugin-repository-password` | no |  | The password for the repository URL to use when resolving the Develocity and CCUD plugins; Consider using secrets to pass the value to this variable. |
| `validate-wrappers` | no | `true` | When 'true' (the default) the action will automatically validate all wrapper jars found in the repository. If the wrapper checksums are not valid, the action will fail. |
| `allow-snapshot-wrappers` | no | `false` | When 'true', wrapper validation will include the checksums of snapshot wrapper jars. Use this if you are running with nightly or snapshot versions of the Gradle wrapper. |
| `gradle-home-cache-strict-match` | no | `false` | When 'true', the action will not attempt to restore the Gradle User Home entries from other Jobs. |
| `workflow-job-context` | no | `${{ toJSON(matrix) }}` | Used to uniquely identify the current job invocation. Defaults to the matrix values for this job; this should not be overridden by users (INTERNAL). |
| `github-token` | no | `${{ github.token }}` | The GitHub token used to authenticate when submitting via the Dependency Submission API. |

</details>

Outputs:

| Output | Description |
| --- | --- |
| `build-scan-url` | Link to the Build Scan® generated by a Gradle build. Note that this output applies to a Step executing Gradle, not to the `setup-gradle` Step itself. |
| `dependency-graph-file` | Path to the GitHub Dependency Graph snapshot file generated by a Gradle build. Note that this output applies to a Step executing Gradle, not to the `setup-gradle` Step itself. |
| `gradle-version` | Version of Gradle that was setup by the action |

Example:

```yaml
steps:
- name: Set up Gradle
  uses: mobilecoinofficial/gh-actions/setup-gradle@v0
```

### setup-java

Wraps [actions/setup-java](https://github.com/actions/setup-java). See upstream for details on each input.

<details><summary>Inputs (20)</summary>

| Input | Required | Default | Description |
| --- | --- | --- | --- |
| `java-version` | no |  | The Java version to set up. Takes a whole or semver Java version. See examples of supported syntax in README file |
| `java-version-file` | no |  | The path to the `.java-version` file. See examples of supported syntax in README file |
| `distribution` | yes |  | Java distribution. See the list of supported distributions in README file |
| `java-package` | no | `jdk` | The package type (jdk, jre, jdk+fx, jre+fx) |
| `architecture` | no |  | The architecture of the package (defaults to the action runner's architecture) |
| `jdkFile` | no |  | Path to where the compressed JDK is located |
| `check-latest` | no | `false` | Set this option if you want the action to check for the latest available version that satisfies the version spec |
| `server-id` | no | `github` | ID of the distributionManagement repository in the pom.xml file. Default is `github` |
| `server-username` | no | `GITHUB_ACTOR` | Environment variable name for the username for authentication to the Apache Maven repository. Default is `$GITHUB_ACTOR` |
| `server-password` | no | `GITHUB_TOKEN` | Environment variable name for password or token for authentication to the Apache Maven repository. Default is `$GITHUB_TOKEN` |
| `settings-path` | no |  | Path to where the settings.xml file will be written. Default is ~/.m2. |
| `overwrite-settings` | no | `true` | Overwrite the settings.xml file if it exists. Default is "true". |
| `gpg-private-key` | no |  | GPG private key to import. Default is empty string. |
| `gpg-passphrase` | no |  | Environment variable name for the GPG private key passphrase. Default is `$GPG_PASSPHRASE`. |
| `cache` | no |  | Name of the build platform to cache dependencies. It can be "maven", "gradle" or "sbt". |
| `cache-dependency-path` | no |  | The path to a dependency file: pom.xml, build.gradle, build.sbt, etc. This option can be used with the `cache` option. If this option is omitted, the action searches for the dependency file in the entire repository. This option supports wildcards and a list of file names for caching multiple dependencies. |
| `job-status` | no | `${{ job.status }}` | Workaround to pass job status to post job step. This variable is not intended for manual setting |
| `token` | no | `${{ github.server_url == 'https://github.com' && github.token \|\| '' }}` | The token used to authenticate when fetching version manifests hosted on github.com, such as for the Microsoft Build of OpenJDK. When running this action on github.com, the default value is sufficient. When running on GHES, you can pass a personal access token for github.com if you are experiencing rate limiting. |
| `mvn-toolchain-id` | no |  | Name of Maven Toolchain ID if the default name of "`${distribution}_${java-version}`" is not wanted. See examples of supported syntax in Advanced Usage file |
| `mvn-toolchain-vendor` | no |  | Name of Maven Toolchain Vendor if the default name of "`${distribution}`" is not wanted. See examples of supported syntax in Advanced Usage file |

</details>

Outputs:

| Output | Description |
| --- | --- |
| `distribution` | Distribution of Java that has been installed |
| `version` | Actual version of the java environment that has been installed |
| `path` | Path to where the java environment has been installed (same as `$JAVA_HOME`) |
| `cache-hit` | A boolean value to indicate an exact match was found for the primary key |

Example:

```yaml
steps:
- name: Set up Java
  uses: mobilecoinofficial/gh-actions/setup-java@v0
  with:
    distribution: temurin
    java-version: '21'
```

### setup-node

Wraps [actions/setup-node](https://github.com/actions/setup-node). See upstream for details on each input.

Inputs:

| Input | Required | Default | Description |
| --- | --- | --- | --- |
| `node-version` | no |  | Version Spec of the version to use. Examples: 12.x, 10.15.1, &gt;=10.15.0. |
| `node-version-file` | no |  | File containing the version Spec of the version to use.  Examples: package.json, .nvmrc, .node-version, .tool-versions. |
| `architecture` | no |  | Target architecture for Node to use. Examples: x86, x64. Will use system architecture by default. |
| `check-latest` | no | `false` | Set this option if you want the action to check for the latest available version that satisfies the version spec. |
| `registry-url` | no |  | Optional registry to set up for auth. Will set the registry in a project level .npmrc and .yarnrc file, and set up auth to read in from env.NODE_AUTH_TOKEN. |
| `scope` | no |  | Optional scope for authenticating against scoped registries. Will fall back to the repository owner when using the GitHub Packages registry (https://npm.pkg.github.com/). |
| `token` | no | `${{ github.server_url == 'https://github.com' && github.token \|\| '' }}` | Used to pull node distributions from node-versions. Since there's a default, this is typically not supplied by the user. When running this action on github.com, the default value is sufficient. When running on GHES, you can pass a personal access token for github.com if you are experiencing rate limiting. |
| `cache` | no |  | Used to specify a package manager for caching in the default directory. Supported values: npm, yarn, pnpm. |
| `package-manager-cache` | no | `true` | Set to false to disable automatic caching. By default, caching is enabled when either devEngines.packageManager or the top-level packageManager field in package.json specifies npm as the package manager. |
| `cache-dependency-path` | no |  | Used to specify the path to a dependency file: package-lock.json, yarn.lock, etc. Supports wildcards or a list of file names for caching multiple dependencies. |
| `mirror` | no |  | Used to specify an alternative mirror to download Node.js binaries from |
| `mirror-token` | no |  | The token used as Authorization header when fetching from the mirror |

Example:

```yaml
steps:
- name: Set up Node
  uses: mobilecoinofficial/gh-actions/setup-node@v0
  with:
    node-version-file: .nvmrc
    cache: npm
```

## Caching

### cache

Wraps [actions/cache](https://github.com/actions/cache).

Inputs:

| Input | Required | Default | Description |
| --- | --- | --- | --- |
| `path` | yes |  | A list of files, directories, and wildcard patterns to cache and restore |
| `key` | yes |  | An explicit key for restoring and saving the cache |
| `restore-keys` | no |  | An ordered multiline string listing the prefix-matched keys, that are used for restoring stale cache if no cache hit occurred for key. Note `cache-hit` returns false in this case. |
| `upload-chunk-size` | no |  | The chunk size used to split up large files during upload, in bytes |
| `enableCrossOsArchive` | no | `false` | An optional boolean when enabled, allows windows runners to save or restore caches that can be restored or saved respectively on other platforms |
| `fail-on-cache-miss` | no | `false` | Fail the workflow if cache entry is not found |
| `lookup-only` | no | `false` | Check if a cache entry exists for the given input(s) (key, restore-keys) without downloading the cache |

Outputs:

| Output | Description |
| --- | --- |
| `cache-hit` | did we get a cache hit? |

Example:

```yaml
steps:
- name: Cache
  uses: mobilecoinofficial/gh-actions/cache@v0
  with:
    path: ~/.cache/example
    key: example-${{ hashFiles('**/lockfile') }}
```

### cache-cargo-packages

Caches the cargo git checkouts and registry under `/opt/cargo`. The cache key is built from `cache_buster`, `additional_keys`, the runner OS and a hash of every `Cargo.toml` and `Cargo.lock`.

Inputs:

| Input | Required | Default | Description |
| --- | --- | --- | --- |
| `cache_buster` | no |  | string to make cache unique |
| `path` | no | `/opt/cargo/git`<br>`/opt/cargo/registry/index`<br>`/opt/cargo/registry/cache` | path to mount cache |
| `additional_keys` | no |  | additional values to add to the cache key |

Outputs:

| Output | Description |
| --- | --- |
| `cache-hit` | did we get a cache hit? |

Example:

```yaml
steps:
- name: Cache cargo packages
  if: "! steps.rust_artifact_cache.outputs.cache-hit"
  uses: mobilecoinofficial/gh-actions/cache-cargo-packages@v0
  with:
    cache_buster: ${{ vars.CACHE_BUSTER }}
    additional_keys: ${{ matrix.network.chain_id }}
```

### cache-go-binaries

Caches Go build output. The cache key is built from `cache_buster`, `additional_keys`, the runner OS and a hash of the `*.go` files, `go.mod` and `go.sum`.

Inputs:

| Input | Required | Default | Description |
| --- | --- | --- | --- |
| `cache_buster` | no |  | string to make cache unique |
| `path` | no | `cache` | path to mount cache |
| `additional_keys` | no |  | additional values to add to the cache key |

Outputs:

| Output | Description |
| --- | --- |
| `cache-hit` | did we get a cache hit? |

Example:

```yaml
steps:
- name: Cache go build binaries
  id: go_artifact_cache
  uses: mobilecoinofficial/gh-actions/cache-go-binaries@v0
  with:
    cache_buster: ${{ vars.CACHE_BUSTER }}
```

### cache-rust-binaries

Caches Rust build artifacts. The cache key is built from `cache_buster`, `additional_keys`, the runner OS and a hash of the `*.rs`, `*.proto`, `Cargo.toml`, `*.edl` and `.cargo/config` files.

Inputs:

| Input | Required | Default | Description |
| --- | --- | --- | --- |
| `cache_buster` | no |  | string to make cache unique |
| `path` | no | `rust_build_artifacts` | path to mount cache |
| `additional_keys` | no |  | additional values to add to the cache key |

Outputs:

| Output | Description |
| --- | --- |
| `cache-hit` | did we get a cache hit? |

Example:

```yaml
steps:
- name: Cache rust build binaries
  id: rust_artifact_cache
  uses: mobilecoinofficial/gh-actions/cache-rust-binaries@v0
  with:
    cache_buster: ${{ vars.CACHE_BUSTER }}
    additional_keys: ${{ matrix.network.chain_id }}
```

## Artifacts

### upload-artifact

Wraps [actions/upload-artifact](https://github.com/actions/upload-artifact).

Inputs:

| Input | Required | Default | Description |
| --- | --- | --- | --- |
| `name` | yes |  | Artifact name |
| `path` | yes |  | A file, directory or wildcard pattern that describes what to upload |
| `retention-days` | no |  | Duration after which artifact will expire in days. 0 means using default retention. |
| `if-no-files-found` | no | `warn` | What to do if no files are found with the given path. Default is 'warn'. |
| `compression-level` | no | `6` | Compression level of the artifact. Default is '6'. |
| `overwrite` | no | `false` | If true, an artifact with a matching name will be deleted before a new one is uploaded. If false, the action will fail if an artifact for the given name already exists. Does not fail if the artifact does not exist. |

Example:

```yaml
steps:
- name: Upload build output
  uses: mobilecoinofficial/gh-actions/upload-artifact@v0
  with:
    name: build-output
    path: dist/
```

### download-artifact

Wraps [actions/download-artifact](https://github.com/actions/download-artifact).

Inputs:

| Input | Required | Default | Description |
| --- | --- | --- | --- |
| `name` | no |  | Name of the artifact to download. If unspecified, all artifacts for the run are downloaded. |
| `path` | no |  | Destination path. Supports basic tilde expansion. Defaults to `$GITHUB_WORKSPACE` |
| `pattern` | no |  | A glob pattern matching the artifacts that should be downloaded. Ignored if name is specified. |
| `merge-multiple` | no | `false` | When multiple artifacts are matched, this changes the behavior of the destination directories. If true, the downloaded artifacts will be in the same directory specified by path. If false, the downloaded artifacts will be extracted into individual named directories within the specified path. |
| `github-token` | no |  | The GitHub token used to authenticate with the GitHub API. This is required when downloading artifacts from a different repository or from a different workflow run. If this is not specified, the action will attempt to download artifacts from the current repository and the current workflow run. |
| `repository` | no | `${{ github.repository }}` | The repository owner and the repository name joined together by "/". If github-token is specified, this is the repository that artifacts will be downloaded from. |
| `run-id` | no | `${{ github.run_id }}` | The id of the workflow run where the desired download artifact was uploaded from. If github-token is specified, this is the run that artifacts will be downloaded from. |

Example:

```yaml
steps:
- name: Download build output
  uses: mobilecoinofficial/gh-actions/download-artifact@v0
  with:
    name: build-output
    path: dist/
```

## Docker

### docker

Builds and optionally pushes an image with docker/metadata-action, docker/setup-buildx-action, docker/login-action and docker/build-push-action. Set `save_digest: 'true'` on each per-platform build to merge them afterwards with [docker-merge-digests](#docker-merge-digests).

<details><summary>Inputs (15)</summary>

| Input | Required | Default | Description |
| --- | --- | --- | --- |
| `build_args` | no |  | New line separated list of ARG=VALUE |
| `context` | no | `.` | docker build context path |
| `dockerfile` | no | `.` | Path to dockerfile |
| `flavor` | no | `latest=false` | New line separated list of docker meta flavor options |
| `platforms` | no |  | comma separated list of platforms to build for linux/amd64,linux/arm64 |
| `emulation` | no | `false` | Use QEMU to emulate other platforms |
| `images` | yes |  | URL/Path to docker image registry |
| `push` | no | `true` | Publish container to docker registry? |
| `tags` | no |  | New line separated list of tags for the docker image |
| `target` | no |  | Sets the target stage to build in Dockerfile |
| `username` | no |  | docker registry user |
| `password` | no |  | docker registry password |
| `outputs` | no |  | override the image output methods https://docs.docker.com/build/exporters/ |
| `save_digest` | no | `false` | save the docker image digest to an artifact |
| `digest_artifact_prefix` | no | `digests` | prefix for the digest artifact |

</details>

Outputs:

| Output | Description |
| --- | --- |
| `tags` | docker/meta-action tags |
| `pushed` | was the docker image published to the registry |
| `digest` | docker image digest |

Example:

```yaml
- name: Docker
  uses: mobilecoinofficial/gh-actions/docker@v0
  with:
    flavor: latest=true
    images: ${{ env.DOCKER_ORG }}/${{ env.REPO }}
    tags: |
      type=ref,event=branch
      type=semver,pattern=v{{version}}
      type=sha
    dockerfile: .internal-ci/docker/Dockerfile.${{ env.REPO }}
```

### docker-merge-digests

Downloads the digest artifacts saved by [docker](#docker) with `save_digest: 'true'`, then creates and pushes a multi-arch manifest list with the generated tags. Use the same `images` and `digest_artifact_prefix` as the build jobs.

Inputs:

| Input | Required | Default | Description |
| --- | --- | --- | --- |
| `flavor` | no | `latest=false` | New line separated list of docker meta flavor options |
| `images` | no |  | URL/Path to docker image registry |
| `tags` | no |  | New line separated list of tags for the docker image |
| `username` | no |  | docker registry user |
| `password` | no |  | docker registry password |
| `digest_artifact_prefix` | no | `digests` | prefix for the digest artifact |

Outputs:

| Output | Description |
| --- | --- |
| `tags` | docker/meta-action tags |

Example:

```yaml
jobs:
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
        password: ${{ secrets.DOCKERHUB_TOKEN }}
```

## Linting

### lint-actions

Runs [actionlint](https://github.com/rhysd/actionlint) on workflow files. Posts findings as PR review comments through reviewdog. With the default `fail_level: error` the step fails when reviewdog finds an error-severity issue. Set `fail_level: none` to only comment, for example while a repo clears existing lint debt.

Inputs:

| Input | Required | Default | Description |
| --- | --- | --- | --- |
| `submodules` | no | `false` | `true`, `false` or `recursive` |
| `level` | no | `error` | Report level for reviewdog [info,warning,error] |
| `fail_level` | no | `error` | Fail the step if reviewdog finds an issue at or above this severity [none,any,info,warning,error] |

Example:

```yaml
jobs:
  lint-actions:
    runs-on: mco-dev-small-x64
    permissions:
      contents: read
      pull-requests: write
    steps:
    - name: Lint GitHub Actions
      uses: mobilecoinofficial/gh-actions/lint-actions@v0
      with:
        fail_level: error
```

### lint-docker

Runs [hadolint](https://github.com/hadolint/hadolint) on Dockerfiles, excluding `*.dockerignore`. Posts findings as PR review comments through reviewdog. With the default `fail_level: error` the step fails when reviewdog finds an error-severity issue. Set `fail_level: none` to only comment, for example while a repo clears existing lint debt.

Inputs:

| Input | Required | Default | Description |
| --- | --- | --- | --- |
| `submodules` | no | `false` | `true`, `false` or `recursive` |
| `level` | no | `error` | Report level for reviewdog [info,warning,error] |
| `fail_level` | no | `error` | Fail the step if reviewdog finds an issue at or above this severity [none,any,info,warning,error] |

Example:

```yaml
steps:
- name: Lint Dockerfiles
  uses: mobilecoinofficial/gh-actions/lint-docker@v0
```

### lint-go

Runs [golangci-lint](https://golangci-lint.run/). Posts findings as PR review comments through reviewdog. With the default `fail_level: error` the step fails when reviewdog finds an error-severity issue. Set `fail_level: none` to only comment, for example while a repo clears existing lint debt.

Inputs:

| Input | Required | Default | Description |
| --- | --- | --- | --- |
| `submodules` | no | `false` | `true`, `false` or `recursive` |
| `level` | no | `error` | Report level for reviewdog [info,warning,error] |
| `fail_level` | no | `error` | Fail the step if reviewdog finds an issue at or above this severity [none,any,info,warning,error] |

Example:

```yaml
steps:
- name: Lint Go
  uses: mobilecoinofficial/gh-actions/lint-go@v0
```

### lint-helm

Runs `helm lint` with [mobilecoinofficial/gha-k8s-toolbox](https://github.com/mobilecoinofficial/gha-k8s-toolbox).

Inputs:

| Input | Required | Default | Description |
| --- | --- | --- | --- |
| `submodules` | no | `false` | `true`, `false` or `recursive` |

Example:

```yaml
steps:
- name: Lint Helm
  uses: mobilecoinofficial/gh-actions/lint-helm@v0
```

### lint-markdown

Runs [markdownlint-cli2](https://github.com/DavidAnson/markdownlint-cli2-action).

Inputs:

| Input | Required | Default | Description |
| --- | --- | --- | --- |
| `config` | no |  | Path of a file to use for the base configuration object (defaults to none) |
| `fix` | no | `false` | Whether to fix supported issues automatically (any truthy value enables) |
| `globs` | no | `*.{md,markdown}` | Glob expression(s) of files to lint (newline-delimited) |
| `separator` | no | newline | String to use as a separator for the "globs" input (defaults to newline) |
| `submodules` | no | `false` | `true`, `false` or `recursive` |

Example:

```yaml
steps:
- name: Lint Markdown
  uses: mobilecoinofficial/gh-actions/lint-markdown@v0
  with:
    globs: |
      **/*.md
      !node_modules
```

### lint-shell

Runs [shellcheck](https://www.shellcheck.net/) on shell scripts. Posts findings as PR review comments through reviewdog. With the default `fail_level: error` the step fails when reviewdog finds an error-severity issue. Set `fail_level: none` to only comment, for example while a repo clears existing lint debt.

Inputs:

| Input | Required | Default | Description |
| --- | --- | --- | --- |
| `submodules` | no | `false` | `true`, `false` or `recursive` |
| `level` | no | `error` | Report level for reviewdog [info,warning,error] |
| `fail_level` | no | `error` | Fail the step if reviewdog finds an issue at or above this severity [none,any,info,warning,error] |

Example:

```yaml
steps:
- name: Lint shell scripts
  uses: mobilecoinofficial/gh-actions/lint-shell@v0
```

### lint-yaml

Runs [yamllint](https://github.com/adrienverge/yamllint). Posts findings as PR review comments through reviewdog. With the default `fail_level: error` the step fails when reviewdog finds an error-severity issue. Set `fail_level: none` to only comment, for example while a repo clears existing lint debt.

Inputs:

| Input | Required | Default | Description |
| --- | --- | --- | --- |
| `submodules` | no | `false` | `true`, `false` or `recursive` |
| `level` | no | `error` | Report level for reviewdog [info,warning,error] |
| `fail_level` | no | `error` | Fail the step if reviewdog finds an issue at or above this severity [none,any,info,warning,error] |

Example:

```yaml
steps:
- name: Lint YAML
  uses: mobilecoinofficial/gh-actions/lint-yaml@v0
  with:
    fail_level: none  # comment only, don't fail the build
```

### terraform-fmt

Wraps [dflook/terraform-fmt](https://github.com/dflook/terraform-github-actions/tree/main/terraform-fmt).

Inputs:

| Input | Required | Default | Description |
| --- | --- | --- | --- |
| `path` | no | `.` | The path containing Terraform files to format. |
| `workspace` | no | `default` | Terraform workspace to inspect when discovering the Terraform version to use, if the version is not otherwise specified. See [dflook/terraform-version](https://github.com/dflook/terraform-github-actions/tree/main/terraform-version#terraform-version-action) for details. |
| `backend_config` | no |  | List of Terraform backend config values, one per line. This is used for discovering the Terraform version to use, if the version is not otherwise specified. See [dflook/terraform-version](https://github.com/dflook/terraform-github-actions/tree/main/terraform-version#terraform-version-action) for details. |
| `backend_config_file` | no |  | List of Terraform backend config files to use, one per line. This is used for discovering the Terraform version to use, if the version is not otherwise specified. See [dflook/terraform-version](https://github.com/dflook/terraform-github-actions/tree/main/terraform-version#terraform-version-action) for details. Paths should be relative to the GitHub Actions workspace |

Example:

```yaml
steps:
- name: terraform fmt
  uses: mobilecoinofficial/gh-actions/terraform-fmt@v0
  with:
    path: terraform/
```

## Rust

### build-downstream-rust-repo

Checks out `remote_repo`, points its `submodule_path` submodule at this commit, and runs `build_cmd`. A failed build does not fail the step: it posts a warning comment on the PR instead. With `report_success: 'true'` it also comments when the build passes. Needs `pull-requests: write`.

Inputs:

| Input | Required | Default | Description |
| --- | --- | --- | --- |
| `remote_repo` | yes |  | The org/repository of the repository to check |
| `submodule_path` | yes |  | The path in the remote repo of the submodule we are going to try and up-rev |
| `build_cmd` | no | `cargo build --release` | The command to build the remote repo |
| `report_success` | no | `false` | Comment on PR when build is successful. |

Example:

```yaml
jobs:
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
        submodule_path: mobilecoin
```

### enclave-measurements

Prints the MRSIGNER and MRENCLAVE of a signed enclave and sets them as outputs. Run it in the `mobilecoin/rust-sgx-base` image the enclave was built with.

Inputs:

| Input | Required | Default | Description |
| --- | --- | --- | --- |
| `enclave_so_path` | no |  | path to the enclave singed.so file |

Outputs:

| Output | Description |
| --- | --- |
| `mrsigner` | Hex value of MRSIGNER measurement |
| `mrenclave` | Hex value of MRENCLAVE measurement |

Example:

```yaml
steps:
- name: Get enclave measurements
  id: measurements
  uses: mobilecoinofficial/gh-actions/enclave-measurements@v0
  with:
    enclave_so_path: build/libenclave.signed.so
- run: echo "MRENCLAVE ${{ steps.measurements.outputs.mrenclave }}"
```

### rust-cargo-check-licenses

Runs [cargo-deny](https://github.com/EmbarkStudios/cargo-deny-action) `check bans licenses sources`, which fails the step. It also runs `check advisories`, which only reports an error annotation and does not fail the step.

No inputs.

Example:

```yaml
steps:
- name: Check Rust licenses
  uses: mobilecoinofficial/gh-actions/rust-cargo-check-licenses@v0
```

### rust-problem-matchers

Adds problem matchers so cargo and rustc errors and warnings show as annotations. Uses [r7kamura/rust-problem-matchers](https://github.com/r7kamura/rust-problem-matchers).

No inputs.

Example:

```yaml
steps:
- name: Rust problem matchers
  uses: mobilecoinofficial/gh-actions/rust-problem-matchers@v0
- run: cargo build
```

### rustsec-audit-check

Installs cargo-audit and runs [rustsec/audit-check](https://github.com/rustsec/audit-check). Run it in the `mobilecoin/rust-base` image. Needs `checks: write` and `issues: write`.

Inputs:

| Input | Required | Default | Description |
| --- | --- | --- | --- |
| `github_token` | yes |  | GitHub token |
| `working-directory` | no | `.` | Directory containing Cargo.lock, relative to the repository root |

Example:

```yaml
jobs:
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
        github_token: ${{ secrets.GITHUB_TOKEN }}
```

## Test and coverage reports

### junit-report

Wraps [mikepenz/action-junit-report](https://github.com/mikepenz/action-junit-report). See upstream for details on each input.

<details><summary>Inputs (41)</summary>

| Input | Required | Default | Description |
| --- | --- | --- | --- |
| `token` | no | `${{ github.token }}` | Specify the token to use to publish the check. |
| `github_token` | no |  | Deprecated syntax to specify github token. |
| `report_paths` | no | `**/junit-reports/TEST-*.xml` | Xml report paths in glob format |
| `group_reports` | no | `true` | Defines if reports are grouped into a combined test result. This |
| `test_files_prefix` | no |  | Prefix to add to test file paths from report files when annotating |
| `exclude_sources` | no |  | Comma seperated list of source folders to ignore for lookup |
| `annotate_only` | no | `false` | Enable to only annotate the results on the files, will not create a check run. |
| `check_annotations` | no | `true` | Defines if the checks will include annotations (This is different than `annotate_only`). |
| `update_check` | no | `false` | Defines if the active check should be updated instead |
| `check_name` | no | `JUnit Test Report` | Check name for test reports. |
| `commit` | no |  | Commit SHA to update the check status. |
| `fail_on_failure` | no | `false` | Fail the build in case a test failure occurred. |
| `fail_on_parse_error` | no | `false` | Fail the build if the test report file can not be parsed. |
| `require_tests` | no | `false` | Fail if no test are found. |
| `require_passed_tests` | no | `false` | Fail if no passed test are found. |
| `include_passed` | no | `false` | Include passed tests in the report |
| `check_title_template` | no |  | Template to configure the title format. Placeholders: {{FILE_NAME}}, {{SUITE_NAME}}, {{TEST_NAME}}, {{CLASS_NAME}}, {{BREAD_CRUMB}}. |
| `bread_crumb_delimiter` | no | `/` | Defines the delimiter characters between the breadcrumb elements. Defaults to: `/`. |
| `summary` | no |  | Additional text to summary output |
| `check_retries` | no | `false` | If a testcase is retried, ignore the original failure. |
| `transformers` | no | `[]` | Provide a regex pattern and target pattern |
| `job_summary` | no | `true` | Enables the publishing of a JOB_SUMMARY with the report. |
| `detailed_summary` | no | `false` | Include table with all test results in summary |
| `flaky_summary` | no | `false` | Include table with all flaky results in summary |
| `verbose_summary` | no | `true` | Include note of missing test annotations in summary. |
| `skip_success_summary` | no | `false` | Skips summaries that would not contain failed tests |
| `include_empty_in_summary` | no | `true` | Include entries in summaries that have 0 count |
| `include_time_in_summary` | no | `false` | Include time in summaries |
| `simplified_summary` | no | `false` | Use icons instead of text to indicate status in summary |
| `group_suite` | no | `false` | If enabled, will group the testcases by test suite in the `detailed_summary` |
| `comment` | no | `false` | Enables a comment being added to the PR with the summary tables (summary has to be enabled). Default: false |
| `updateComment` | no | `true` | Enables updating the prior comment if one already exists. Default: true |
| `annotate_notice` | no | `false` | Annotate passed tests along with warning and failed ones |
| `follow_symlink` | no | `false` | Enables the file globber to follow symlinks. Default: false |
| `job_name` | no | `${{ github.job }}` | Specify the name of a check to update |
| `annotations_limit` | no |  | Specify the limit for annotations. This will also interrupt parsing all test-suites if the limit is reached. |
| `skip_annotations` | no |  | Setting this flag will result in no annotations being added to the run. |
| `truncate_stack_traces` | no | `true` | Truncate stack traces from test output to 2 lines in annotations |
| `resolve_ignore_classname` | no | `false` | Force ignore test case classname from the xml report (This can help fix issues with some tools/languages) |
| `skip_comment_without_tests` | no | `false` | Disable commenting if no tests are detected |
| `pr_id` | no |  | PR number to comment on (useful for workflow_run contexts) |

</details>

Example:

```yaml
steps:
- name: Publish test report
  if: always()
  uses: mobilecoinofficial/gh-actions/junit-report@v0
  with:
    report_paths: '**/build/test-results/**/TEST-*.xml'
```

### kover-report

Wraps [mi-kas/kover-report](https://github.com/mi-kas/kover-report) to comment Kotlin coverage on the PR.

Inputs:

| Input | Required | Default | Description |
| --- | --- | --- | --- |
| `path` | yes |  | Path to the generated kover report xml file |
| `token` | no | `${{ github.token }}` | Github personal token to add commits to the pull request |
| `title` | no |  | Title for the pull request comment |
| `update-comment` | no | `false` | Update the coverage report comment instead of creating a new one. Requires title to be set. |
| `min-coverage-overall` | no |  | The minimum code coverage that is required to pass for overall project |
| `min-coverage-changed-files` | no |  | The minimum code coverage that is required to pass for changed files |
| `coverage-counter-type` | no |  | Report counter type (`INSTRUCTION``, `LINE` or `BRANCH`) to calculate coverage metrics. |

Outputs:

| Output | Description |
| --- | --- |
| `coverage-overall` | The overall coverage of the project |
| `coverage-changed-files` | The total coverage of all changed files |

Example:

```yaml
steps:
- name: Coverage report
  uses: mobilecoinofficial/gh-actions/kover-report@v0
  with:
    path: build/reports/kover/report.xml
    title: Code coverage
    update-comment: 'true'
```

## Releases and tagging

### gh-release

Wraps [softprops/action-gh-release](https://github.com/softprops/action-gh-release).

<details><summary>Inputs (14)</summary>

| Input | Required | Default | Description |
| --- | --- | --- | --- |
| `body` | no |  | Note-worthy description of changes in release |
| `body_path` | no |  | Path to load note-worthy description of changes in release from |
| `name` | no |  | Gives the release a custom name. Defaults to tag name |
| `tag_name` | no |  | Gives a tag name. Defaults to github.GITHUB_REF |
| `draft` | no |  | Creates a draft release. Defaults to false |
| `prerelease` | no |  | Identify the release as a prerelease. Defaults to false |
| `files` | no |  | Newline-delimited list of path globs for asset files to upload |
| `fail_on_unmatched_files` | no |  | Fails if any of the `files` globs match nothing. Defaults to false |
| `repository` | no |  | Repository to make releases against, in &lt;owner&gt;/&lt;repo&gt; format |
| `token` | no | `${{ github.token }}` | Authorized secret GitHub Personal Access Token. Defaults to github.token |
| `target_commitish` | no |  | Commitish value that determines where the Git tag is created from. Can be any branch or commit SHA. |
| `discussion_category_name` | no |  | If specified, a discussion of the specified category is created and linked to the release. The value must be a category that already exists in the repository. If there is already a discussion linked to the release, this parameter is ignored. |
| `generate_release_notes` | no |  | Whether to automatically generate the name and body for this release. If name is specified, the specified name will be used; otherwise, a name will be automatically generated. If body is specified, the body will be pre-pended to the automatically generated notes. |
| `append_body` | no |  | Append to existing body instead of overwriting it. Default is false. |

</details>

Example:

```yaml
steps:
- name: Create release
  uses: mobilecoinofficial/gh-actions/gh-release@v0
  with:
    generate_release_notes: true
    files: dist/*
```

### gh-release-downloader

Wraps [robinraju/release-downloader](https://github.com/robinraju/release-downloader).

Inputs:

| Input | Required | Default | Description |
| --- | --- | --- | --- |
| `repository` | no | `${{ github.repository }}` | The source repository path. Expected format {owner}/{repo} |
| `latest` | no | `false` | A flag to choose between latest release and remaining releases |
| `preRelease` | no | `false` | A flag to download from prerelease. It should be combined with latest flag |
| `tag` | no |  | The github tag to download the release from |
| `fileName` | no |  | Name of the file to download (use '*' to download all assets other than tarball or zipball) |
| `tarBall` | no | `false` | Download tarball from assets |
| `zipBall` | no | `false` | Download zipball from assets |
| `out-file-path` | yes | `.` | Relative path under `$GITHUB_WORKSPACE` to place the downloaded files |
| `extract` | no | `false` | If the downloaded assets should be extracted to `out-file-path`. Supports tar, tar.gz and zip |
| `token` | no | `${{ github.token }}` | Github token to access private repos |
| `github-api-url` | no | `https://api.github.com` | The URL of the Github API, only use this input if you are using Github Enterprise |
| `releaseId` | no |  | The release id to download the file from |

Outputs:

| Output | Description |
| --- | --- |
| `tag_name` | The github tag used to download the release |
| `release_name` | The release name / title |
| `downloaded_files` | The array of downloaded files, useful when using wildcard '*' to download multiple files. |

Example:

```yaml
steps:
- name: Download release asset
  uses: mobilecoinofficial/gh-actions/gh-release-downloader@v0
  with:
    repository: mobilecoinofficial/example
    tag: v1.2.3
    fileName: '*.tar.gz'
    out-file-path: downloads
```

### sentry-release

Wraps [getsentry/action-release](https://github.com/getsentry/action-release). See upstream for details on each input.

<details><summary>Inputs (24)</summary>

| Input | Required | Default | Description |
| --- | --- | --- | --- |
| `sentry_auth_token` | yes |  | Authentication token for Sentry. SENTRY_AUTH_TOKEN environment variable. |
| `sentry_org` | yes |  | The organization slug in Sentry. SENTRY_ORG environment variable. |
| `sentry_project` | yes |  | The project slug in Sentry. SENTRY_PROJECT environment variable. |
| `sentry_url` | no | `https://sentry.io` | The Sentry server URL. SENTRY_URL environment variable. |
| `environment` | no |  | Set the environment for this release. E.g. "production" or "staging". Omit to skip adding deploy to release. |
| `sourcemaps` | no |  | Space-separated list of paths to JavaScript source maps. Omit to skip uploading sourcemaps. |
| `inject` | no | `true` | Injects Debug IDs into source files and source maps to ensure proper un-minifcation of your stacktraces. Does nothing if "sourcemaps" was not set. |
| `dist` | no |  | Unique identifier for the distribution, used to further segment your release. Usually your build number. |
| `finalize` | no | `true` | When false, omit marking the release as finalized and released. |
| `ignore_missing` | no | `false` | When the flag is set and the previous release commit was not found in the repository, will create a release with the default commits count instead of failing the command. |
| `ignore_empty` | no | `false` | When the flag is set, command will not fail and just exit silently if no new commits for a given release have been found. |
| `started_at` | no |  | Unix timestamp of the release start date. Omit for current time. |
| `release` | no |  | Identifier that uniquely identifies the release. Should match the "release" property in your Sentry SDK init call if one was set. Omit to auto-generate one. |
| `release_prefix` | no |  | Value prepended to auto-generated release version. |
| `set_commits` | no |  | Specify whether to set commits for the release. When "manual", you need to provide the repository, commit, and previous commit. One of: "auto", "skip", "manual" |
| `repo` | no |  | The repository to set commits for in "repo-owner/repo-name" format. Only used when "set_commits" is "manual". |
| `commit` | no |  | The commit SHA of the current release you are creating. Only used when "set_commits" is "manual". |
| `previous_commit` | no |  | The commit SHA of the previous release. Required when "set_commits" is "manual". |
| `projects` | no |  | Space-separated list of projects. Defaults to the env variable "SENTRY_PROJECT" if not provided. |
| `url_prefix` | no |  | Adds a prefix to source map urls after stripping them. |
| `strip_common_prefix` | no | `false` | Will remove a common prefix from uploaded filenames. Useful for removing a path that is build-machine-specific. Note: Will not remove common prefixes across two or more directories provided to "sourcemap". E.g. Setting "sourcemap": "./dist/js ./dist/asset/js" will strip "./dist" for the first directory and "./dist/assets/js" for the |
| `working_directory` | no |  | Directory to collect sentry release information from. Useful when collecting information from a non-standard checkout directory. |
| `disable_telemetry` | no | `false` | The action sends telemetry data and crash reports to Sentry. This helps us improve the action. You can turn this off by setting this flag. |
| `disable_safe_directory` | no | `false` | The action needs access to the repo it runs in. For that we need to configure git to mark the repo directory a safe directory. You can turn this off by setting this flag. |

</details>

Example:

```yaml
steps:
- name: Sentry release
  uses: mobilecoinofficial/gh-actions/sentry-release@v0
  with:
    sentry_auth_token: ${{ secrets.SENTRY_AUTH_TOKEN }}
    sentry_org: example-org
    sentry_project: example-project
    environment: production
```

### short-sha

Sets the output `short_sha` to `sha-` followed by the first 7 characters of `GITHUB_SHA`, for example `sha-1a2b3c4`. This matches docker/metadata-action's `type=sha` tag.

No inputs.

Outputs:

| Output | Description |
| --- | --- |
| `short_sha` | Short SHA (7) of the commit |

Example:

```yaml
steps:
- name: Short SHA
  id: short_sha
  uses: mobilecoinofficial/gh-actions/short-sha@v0
- run: echo "${{ steps.short_sha.outputs.short_sha }}"
```

### tag

Bumps and pushes a semver tag with [anothrNick/github-tag-action](https://github.com/anothrNick/github-tag-action). With `major_only: 'true'` it computes the next major-only tag (`v1`, `v2`, ...) with craig-day/compute-tag instead.

Inputs:

| Input | Required | Default | Description |
| --- | --- | --- | --- |
| `github_token` | yes |  | Github token passed into setup to prevent api rate limiting |
| `with_v` | no | `true` | prepend 'v' to tag version |
| `default_bump` | no | `patch` | bump major, minor or patch by default |
| `major_only` | no | `false` | use only major versioning (v1, v2, v3, etc) |
| `custom_tag` | no |  | use a custom tag instead of bumping |

Example:

```yaml
steps:
- name: Bump tag
  uses: mobilecoinofficial/gh-actions/tag@v0
  with:
    github_token: ${{ secrets.GITHUB_TOKEN }}
    default_bump: minor
```

## Repository automation

### git-town

Runs [git-town/action](https://github.com/git-town/action) to show the branch stack in PR descriptions, skipping single-branch stacks. Needs `contents: read` and `pull-requests: write`.

Inputs:

| Input | Required | Default | Description |
| --- | --- | --- | --- |
| `main-branch` | no | `main` | The main branch to use for git-town commands |

Example:

```yaml
jobs:
  git-town:
    runs-on: mco-dev-small-x64
    permissions:
      contents: read
      pull-requests: write
    steps:
    - name: git-town
      uses: mobilecoinofficial/gh-actions/git-town@v0
```

### github-issue-labeler

Wraps [github/issue-labeler](https://github.com/github/issue-labeler) to label issues and PRs by matching their content against a regex config file.

Inputs:

| Input | Required | Default | Description |
| --- | --- | --- | --- |
| `github-token` | yes |  | GitHub token to use for authentication |
| `configuration-path` | no | `.github/triage-labeler.yaml` | Path to the configuration file for the labeler |
| `enable-versioned-regex` | no | `0` | Enable versioned regex support (0 or 1) |

Example:

```yaml
steps:
- name: Label
  uses: mobilecoinofficial/gh-actions/github-issue-labeler@v0
  with:
    github-token: ${{ secrets.GITHUB_TOKEN }}
```

### publish-buf

Installs buf and pushes the protos at `path` to [buf.build](https://buf.build).

Inputs:

| Input | Required | Default | Description |
| --- | --- | --- | --- |
| `buf_token` | yes |  | buf.build api token |
| `path` | yes |  | path to protos |

Example:

```yaml
steps:
- name: Publish protos
  uses: mobilecoinofficial/gh-actions/publish-buf@v0
  with:
    buf_token: ${{ secrets.BUF_TOKEN }}
    path: proto
```
