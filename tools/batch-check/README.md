# Checking the controller search

Can you finish in 167 turns if you have to let go of both controls
for the last 15 turns? How about 16? From the project root, try

    printf '152 167 1\n151 167 1\n' | go run tools/batch.go -tape

Each line gives a start turn (inclusive), an end turn (exclusive)
and the allowed actions as a bit mask. Add 1 for neither control,
2 for gas, 4 for clutch and 8 for both. Outside the interval all
four actions are allowed. The fourth output field is 1 if the car
can cross. With `-tape`, the remaining fields give the initial phase,
tachometer, clutch, distance at the end and 167 actions numbered
0 through 3 in the same order. `no-survivor` means crossing requires
blowing the engine on the final turn.

To check the full search use Go and a C++20 compiler. The optional
second command also needs hyperfine.

    tools/batch-check/check.sh
    tools/batch-check/check.sh --bench

The first command computes a reference for every nonempty interval of
167 turns and every nonempty subset of four actions. The C++ program
first computes the best distance to every reachable state. It checks
that no prefix of 166 or fewer turns crosses the line. Then it computes
the best unrestricted continuation and retains all states capable of
finishing. For each end turn and action mask it works backwards through
the restricted interval. Two passes distinguish distance credit on the
last turn from survival. The Go search works forward from each start
turn, using its own transition function and a different state order.

The check compares all 210,420 decisions and replays each surviving
167-action tape, including its initial phase, tach and clutch, mask and
distance. It rejects a changed distance, forbidden action, missing
witness and changed decision. Of 97,263 positive decisions, only
`155 167 8` requires blowing the engine on the last turn. The other
97,262 produce surviving witnesses with 97,221 distinct action strings.
Each witness is counted once per restriction it answers.

The benchmark times the Go search, output, independent checks against
a cached reference and replay of all surviving tapes. It excludes
compilation and the initial reference calculation.

This is a search of the game 1 rules from 512 abstract starts.
It doesn't establish that a given start can be reached from reset.
The [Rattle proof](../../PROOF.md) checks the cartridge separately.
