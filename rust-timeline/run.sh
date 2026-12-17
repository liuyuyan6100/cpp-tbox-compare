#!/bin/sh
set -eu
cd "$(dirname "$0")"
case "${1:-compare}" in
    compare) exec ./bin/compare ;;
    levels) exec ./bin/info levels ;;
    check) exec sha256sum -c SHA256SUMS ;;
    marks) exec ./bin/compare marks ;;
    *) echo '用法 ./run.sh [compare|levels|check|marks]' >&2; exit 2 ;;
esac
