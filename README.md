# Gemara dogfooding: proof of concept

A small version of the OpenSSF Gemara mentorship project "Dogfooding Gemara's Onboarding": Gemara's own
features, failure modes and CI checks written as Gemara artifacts, validated against the published schema, plus
one control that already runs and writes an evaluation log.

| File | Gemara artifact | What it holds |
| --- | --- | --- |
| `catalogs/go-gemara-capabilities.yaml` | CapabilityCatalog (Layer 2) | 5 capabilities of the specs and go-gemara |
| `catalogs/gemara-drift-threats.yaml` | ThreatCatalog (Layer 2) | 5 drift threats, each linked to the capabilities it breaks |
| `catalogs/gemara-ci-controls.yaml` | ControlCatalog (Layer 2) | 4 CI self-checks, each linked to its threats |
| `evaluations/drift-matrix-*.yaml` | EvaluationLog (Layer 5) | Output of control CTL-02, written by `scripts/drift_matrix.py` |
| `friction-log.md` | | My newcomer friction log |

## Run it

```bash
go install cuelang.org/go/cmd/cue@v0.18.0
python3 scripts/drift_matrix.py     # writes evaluations/drift-matrix-<date>.yaml
./scripts/validate.sh               # cue vet every artifact against github.com/gemaraproj/gemara@v1.6.0
```

`.github/workflows/dogfood.yml` runs both on every push and weekly.

## Results on 15 December 2026

| What I checked | Expected | Result |
| --- | --- | --- |
| Capability, threat and control catalogs against gemara@v1.6.0 | pass cue vet | All 3 pass |
| A threat pointing at a group that doesn't exist | rejected | Rejected by the schema's group check |
| A mapping reference with a plain file path as its url | rejected (as reported in website #81) | Rejected: the url must have a URI scheme. Reproduces #81 |
| Control CTL-02: go-gemara's schema version vs the latest spec tag | same version | go-gemara main builds from v1.5.0; latest spec tag is v1.6.0. Logged as Needs Review |
| The evaluation log itself | passes cue vet as an EvaluationLog | Passes |

## What it taught me

1. **The schema catches broken links between artifacts.** Groups and mapping references are checked, so a threat
   catalog can't point at a capability group that isn't there.
2. **The plain-path problem is real.** Writing a mapping reference by hand, the schema rejects `catalogs/x.yaml`
   and accepts `file://catalogs/x.yaml`, while the docs suggest a plain path works. That is threat THR-03.
3. **Drift can be measured, not argued about.** go-gemara exposes `gemara.SchemaVersion`, so one script can turn
   "is the SDK behind the spec?" into an evaluation log every week.
