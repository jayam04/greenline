#!/usr/bin/env bash
set -euo pipefail
repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
tmp_dir="$(mktemp -d)"
created_cloud_env=false
cleanup() {
  if [[ "$created_cloud_env" == true ]]; then rm -f "$repo_root/.env.cloud"; fi
  rm -rf "$tmp_dir"
}
trap cleanup EXIT
cat > "$tmp_dir/docker" <<'DOCKER'
#!/usr/bin/env bash
printf '<%s>\n' "$@"
printf '<ENV=%s>\n<DB_TARGET=%s>\n<NEXT_PUBLIC_AUTH0_ENABLED=%s>\n' "${ENV:-}" "${DB_TARGET:-}" "${NEXT_PUBLIC_AUTH0_ENABLED:-}"
DOCKER
chmod +x "$tmp_dir/docker"
run_cli() { PATH="$tmp_dir:$PATH" "$repo_root/greenline" "$@"; }
assert_contains() {
  local output="$1" expected="$2"
  if [[ "$output" != *"$expected"* ]]; then
    printf 'Expected output to contain %s\nGot:\n%s\n' "$expected" "$output" >&2
    exit 1
  fi
}

output="$(run_cli up)"
assert_contains "$output" '<--profile>'
assert_contains "$output" '<dev>'
assert_contains "$output" '<localdockerdb>'
assert_contains "$output" '<ENV=dev>'
assert_contains "$output" '<DB_TARGET=localdockerdb>'
assert_contains "$output" '<NEXT_PUBLIC_AUTH0_ENABLED=false>'
assert_contains "$output" '<up>'
assert_contains "$output" '<--build>'
assert_contains "$output" '<-d>'

if [[ ! -f "$repo_root/.env.cloud" ]]; then
  if run_cli build --db cloud >"$tmp_dir/missing.out" 2>&1; then
    echo 'Expected missing .env.cloud to fail' >&2
    exit 1
  fi
  assert_contains "$(cat "$tmp_dir/missing.out")" '.env.cloud'
  : > "$repo_root/.env.cloud"
  created_cloud_env=true
fi
output="$(run_cli build --env prod --db cloud --auth auth0)"
assert_contains "$output" '<.env.cloud>'
assert_contains "$output" '<prod>'
assert_contains "$output" '<ENV=prod>'
assert_contains "$output" '<DB_TARGET=cloud>'
assert_contains "$output" '<NEXT_PUBLIC_AUTH0_ENABLED=true>'
assert_contains "$output" '<build>'

output="$(run_cli down --env prod --db cloud --auth auth0)"
assert_contains "$output" '<down>'
assert_contains "$output" '<--profile>'
assert_contains "$output" '<prod>'
if [[ "$output" == *'--volumes'* ]]; then
  echo 'down must preserve volumes' >&2
  exit 1
fi
if run_cli up --env staging >"$tmp_dir/invalid.out" 2>&1; then
  echo 'Expected invalid environment to fail' >&2
  exit 1
fi
assert_contains "$(cat "$tmp_dir/invalid.out")" 'dev|prod'
echo 'Greenline CLI tests passed.'
