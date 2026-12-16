#!/usr/bin/env sh
# Validate every artifact against the pinned Gemara schema version.
set -eu
V=${GEMARA_VERSION:-v1.6.0}
cue vet -c -d '#CapabilityCatalog' "github.com/gemaraproj/gemara@$V" catalogs/go-gemara-capabilities.yaml
cue vet -c -d '#ThreatCatalog'     "github.com/gemaraproj/gemara@$V" catalogs/gemara-drift-threats.yaml
cue vet -c -d '#ControlCatalog'    "github.com/gemaraproj/gemara@$V" catalogs/gemara-ci-controls.yaml
for f in evaluations/*.yaml; do
  [ -e "$f" ] && cue vet -c -d '#EvaluationLog' "github.com/gemaraproj/gemara@$V" "$f"
done
echo "all artifacts pass cue vet against gemara@$V"
