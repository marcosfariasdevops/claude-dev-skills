#!/bin/sh
# The Rust and QML gate, as CI runs it: formatting, clippy with warnings as errors, the tests, then qmllint on every
# QML file. Run it in the dev box: sh scripts/dev/box sh scripts/check/rust.sh
# With a part it checks that part's crates alone, as the CI job of that part runs it in its own image:
#   sh scripts/check/rust.sh             the whole workspace (the dev box)
#   sh scripts/check/rust.sh shared      every crate but the frontends .standard.toml lists (frontends = ["kde"] leaves out
#                                        crates/frontend-kde), in the base image; the whole workspace when it lists none
#   sh scripts/check/rust.sh <frontend>  crates/frontend-<frontend>, in that frontend's image
set -eu
cd "$(dirname "$0")/../.."
frontends=$(sed -n 's/^frontends *= *\[\(.*\)\] *$/\1/p' .standard.toml | tr -d '",')
part=${1:-}
if [ -z "$part" ] || { [ "$part" = shared ] && [ -z "$frontends" ]; }; then
  dirs=crates
  set -- --workspace
  cargo fmt --all --check
else
  case $part in
    shared)
      dirs=
      for dir in crates/*/; do
        dir=${dir%/}
        case " $frontends " in *" ${dir#crates/frontend-} "*) continue ;; esac
        dirs="$dirs $dir"
      done ;;
    *)
      [ -f "crates/frontend-$part/Cargo.toml" ] || { echo "no crate crates/frontend-$part" >&2; exit 2; }
      dirs=crates/frontend-$part ;;
  esac
  set --
  for dir in $dirs; do set -- "$@" -p "$(sed -n 's/^name *= *"\(.*\)"$/\1/p' "$dir/Cargo.toml" | head -n 1)"; done
  cargo fmt "$@" --check
fi
cargo clippy "$@" --all-targets --locked -- -D warnings
cargo test "$@" --locked
# why: qmllint only reads Kirigami's types from the installed module, so it gets the system QML import path, and the app's own
# module (written by build.rs under the real target dir, which CI moves with CARGO_TARGET_DIR). Only the part's QML: the shared
# crates have none, and the base image no Qt.
# qmllint 6.11 exits 0 on warnings, so --max-warnings 0 is what makes one fail the gate
# shellcheck disable=SC2086 # why: $dirs is a list of crate directories, split on purpose
find $dirs -name '*.qml' -not -path '*/target/*' -print0 |
  xargs -0 -r /usr/lib64/qt6/bin/qmllint --max-warnings 0 -I /usr/lib64/qt6/qml -I "${CARGO_TARGET_DIR:-target}/cxxqt/qml_modules"
