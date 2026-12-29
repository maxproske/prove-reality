#!/usr/bin/env bash
# tools/timing.sh ROM BINARY [timing|upset]. Bits 0, 1, 2 mean reset, left, fire.
# Index 0 precedes the first VSYNC strobe. Both difficulty switches are A.
set -euo pipefail
mode=${3:-timing}
[[ $mode == timing || $mode == upset ]]
[[ $(wc -c < "$1") -eq 2048 ]]
{
    od -An -v -tu1 "$1"
    awk 'BEGIN {
        key[16] = 1
        for (i = 17; i <= 173; i += 2) key[i] = 2
        for (i = 455; i <= 501; i += 2) key[i] = 2
        n = split("207 235 285 347 365 391 409 419 447 451", left)
        for (i = 1; i <= n; i++) key[left[i]] = 2
        for (i = 165; i <= 207; i += 2) if (i != 177) key[i] += 4
        n = split("221 225 229 233 237 241 249 257 265 273 281 287 289 305 321 337 349 353 367 369 385 393 401 411 421 433 453", fire)
        for (i = 1; i <= n; i++) key[fire[i]] += 4
        for (i = 0; i <= 507; i++) print key[i] + 0
    }'
} | "$2" "$mode"
