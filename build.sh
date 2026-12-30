#!/usr/bin/env bash
BASE="/Users/peterneal/Library/CloudStorage/OneDrive-RCVDA-RCVDA/Data/Local Authorities"
HERE="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$HERE/data"
build_one () {
  python3 "$HERE/build_sqlite.py" "$BASE" "$1" "$2" "/tmp/_$3-whole.db"
  python3 "$HERE/partition.py" "/tmp/_$3-whole.db" "$3" "$HERE/data"
  rm -f "/tmp/_$3-whole.db"
}
build_one "Redcar & Cleveland Borough Council (RCBC)" "Redcar & Cleveland" rcbc
build_one "Darlington Borough Council (DBC)" "Darlington" dbc
build_one "Hartlepool Borough Council (HBC)" "Hartlepool" hbc
build_one "Middlesbrough Council (MBC)" "Middlesbrough" mbc
build_one "Stockton-on-Tees Borough Council (SBC)" "Stockton-on-Tees" sbc
echo "Built:"; ls -lah "$HERE/data"/*.db | awk '{print $5, $9}'
