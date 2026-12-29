# Can I get a real 5.51 after the finish?

Yes. Sit **18,000 km** away. You'll need a good telescope.

In the [timed run](../RIOT.md#a-timed-run) the earlier 5.51 is
genuine. The car has yet to reach the line. The later 5.57 is
also genuine. The car has stopped. You can receive the entire
earlier score after the crossing and before the Atari even
sends the first sample of the later one.

## Three clocks

Use flat spacetime and clocks synchronized in the Atari's frame.
Start them all at the instant the countdown expires. For each
of the 320 raster samples, send a prompt signal directly from
the Atari. Allow 10 µs of timing error in either direction,
independently per sample. Allow all the placements and latch
delays of the [scan proof](../proofs/Scan.antt).

| Event | Time in that frame |
| --- | ---: |
| Atari sends the running 5.51, nominal samples | 5.480686–5.481145 s |
| Receiver 8,800 km away gets those samples | 5.510030–5.510509 s |
| Car crosses the line | 5.540539 s to the nearest µs |
| Receiver 18,000 km away gets the running score | 179–658 µs after crossing |
| Atari sends the final 5.57, nominal samples | 5.547439–5.547898 s |

[WatchEcho.replay](WatchEcho.antt) uses [the same CPU execution](WatchTiming.antt)
for the digits, the time of each scan and the crossing write.
The earlier samples all left before the crossing, the final ones
after the stop. The calculation uses the actual colour-clock
index, including the location within the row.

**Nobody has received news of the finish first.** A signal sent
at the crossing would reach the more distant receiver at least
59 ms after the earlier samples. If your stopwatch starts when
you receive the countdown signal, the common delay cancels.
The numbers in the table require a clock already synchronized
with the Atari. With only the picture you still can't certify a
finish.

## Would there be anything in the photograph?

[WatchDark](WatchDark.antt) applies the [photon bound](PHOTONS.md)
to two candidate films, each with a single scan and the same
per-position brightness ceiling as that experiment. Give the
detector a 4 mm pupil. Let it catch every score photon through
the pupil. Even then the chance of getting **one or more** is
at most 51 in a billion at 8,800 km and 12 in a billion at
18,000 km. No independence assumption is needed.

That's a separate condition on the light budget. The timing
proof uses ideal signals. The timed replay doesn't measure
the brightness or model a thousand-mile optical path through
air. An amplified relay, a larger telescope or recording the
video locally and mailing it to yourself changes the experiment.
