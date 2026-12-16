"""Control CTL-02: does go-gemara's main branch build from the latest Gemara specification release?

Reads gemara.SchemaVersion from go-gemara's version.go and the latest semver tag of gemaraproj/gemara, and writes
the result as a Gemara EvaluationLog in evaluations/. Uses only git, so it runs anywhere git can reach GitHub.
"""
import datetime as dt, os, re, subprocess, tempfile

SPEC = "https://github.com/gemaraproj/gemara"
SDK = "https://github.com/gemaraproj/go-gemara"


def latest_tag(repo):
    out = subprocess.run(["git", "ls-remote", "--tags", "--refs", repo], check=True, capture_output=True, text=True).stdout
    tags = [l.split("refs/tags/")[1] for l in out.splitlines() if re.search(r"refs/tags/v\d+\.\d+\.\d+$", l)]
    return max(tags, key=lambda t: tuple(int(x) for x in t[1:].split(".")))


def sdk_schema_version():
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(["git", "clone", "-q", "--depth", "1", SDK, d], check=True)
        sha = subprocess.run(["git", "-C", d, "rev-parse", "HEAD"], check=True, capture_output=True, text=True).stdout.strip()
        src = open(os.path.join(d, "version.go")).read()
    return re.search(r'SchemaVersion\s*=\s*"([^"]+)"', src).group(1), sha


def main():
    start = dt.datetime.now(dt.timezone.utc).replace(microsecond=0)
    spec = latest_tag(SPEC)
    sdk, sha = sdk_schema_version()
    end = dt.datetime.now(dt.timezone.utc).replace(microsecond=0)
    ok = sdk == spec
    result = "Passed" if ok else "Needs Review"
    msg = (f"go-gemara main ({sha[:7]}) builds from spec {sdk}; latest spec tag is {spec}."
           + ("" if ok else " Either regenerate, or record why the SDK stays on the older version."))
    iso = lambda t: t.isoformat().replace("+00:00", "Z")
    day = start.date().isoformat()
    log = f"""metadata:
  id: drift-matrix-{day}
  type: EvaluationLog
  gemara-version: v1.6.0
  description: Weekly drift check for control CTL-02 (SDK tracks the latest specification release).
  author:
    id: drift-matrix
    name: scripts/drift_matrix.py
    type: Software
  mapping-references:
    - id: gemara-dogfood-controls
      title: CI self-checks for the Gemara project - controls
      version: 0.1.0
      url: file://catalogs/gemara-ci-controls.yaml
target:
  id: go-gemara
  name: go-gemara
  type: Software
  uri: {SDK}
result: {result}
evaluations:
  - name: SDK tracks the latest specification release
    result: {result}
    message: "{msg}"
    control:
      reference-id: gemara-dogfood-controls
      entry-id: CTL-02
    assessment-logs:
      - requirement:
          reference-id: gemara-dogfood-controls
          entry-id: CTL-02.01
        description: Compare gemara.SchemaVersion on go-gemara main with the latest semver tag of gemaraproj/gemara.
        result: {result}
        message: "{msg}"
        applicability: [scheduled]
        steps:
          - read SchemaVersion from go-gemara version.go
          - list semver tags of gemaraproj/gemara
          - compare the two versions
        steps-executed: 3
        start: {iso(start)}
        end: {iso(end)}
"""
    os.makedirs("evaluations", exist_ok=True)
    path = f"evaluations/drift-matrix-{day}.yaml"
    open(path, "w").write(log)
    print(path, "->", result, "|", msg)


if __name__ == "__main__":
    main()
