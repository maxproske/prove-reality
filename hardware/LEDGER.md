# Dragster proof ledger

## 0 open hardware arguments in [cold-television](Broadcast.antt)

**None of the 41 hardware premise families at `19c28ce` remains in the
signature.** Eight proof inputs remain, all checked on the supplied
data. Seven come from the cartridge check and one from the CPU checker.
The histories, release delay and initial machine state are universally
quantified. The indexed frame conclusion still has its frame selectors.
The finish test at every TV sample has no frame or PC condition.

**Seven physical questions remain.** Does every working NTSC console
fit the CPU, TIA, clock, wiring, reset, memory and receiver models?
The count above measures the formal arguments removed. It gives no
percentage of physical correspondence established.

### Next steps

Start with [an independent audit and clean build](NEXT.md), then
test the physical assumptions most likely to affect execution.
The [proof guide](../PROOF.md#what-you-still-have-to-trust) describes
the model and toolchain boundaries.

### Has September 1982 reached you yet?

[BridgeReport.checked](BridgeReport.antt) takes the original
[finish](SkyFinish.antt) and [light](GlowReport.antt) to a proposed
[receiver 45 light years away](BRIDGEVIEW.md). It checks the
window, resolution of the nominal centres, propagation delay
and a conditional error bound for individually registered counts.
The date, location, room, spectral fractions and instrument
assumptions are inputs. The [replay with diffraction](replay/BRIDGE.md)
is a separate numerical test on seven races.

All 1,244 build inputs matched. Inventory SHA-256 was
`064f701fc5bdfedd0756209b88ee4cd00f6dce93355c6b52384372aa2fb603bf`.
The build took 892 s. The full checker accepted all paths in
308 s and the cartridge check proved `screen` in 415 s. The
checks ran concurrently. A clean native run checked 1,156 modules and 166,628
declarations in 71.50 s. The isolated check rejected 24 changes,
including a smaller aperture, a narrower window, a reversed sky
component and a different counting threshold. The replay rejected
13 altered records, including a changed last picture. The restored
versions passed.

### Can Todd borrow a black hole?

[BorrowReport.checked](BorrowReport.antt) takes the existing
[screen and clock result](SkyFinish.antt) and adds the
[two-flash experiment](RELAY.md). It bounds the mass for any
number of relative turns in this family, approaches the bound
with stable separated orbits, and supplies solutions over both
catalogue mass intervals. The watch reads 5.51. The original
screen result still applies.

All 1,236 build inputs matched. Inventory SHA-256 was
`4824e55791e30cd33ef6d9877214f11f20691642af57d78181a8537c9af6d32b`.
The build took 1,136 s and the two checks ran concurrently.
The full checker accepted all paths in 294 s. The cartridge
check proved `screen` in 419 s. A separate clean native check
covered 1,148 modules and 166,557 declarations with no errors.
The isolated test rejected 26 altered propositions, including
a missed flash, an incorrect tide and a tighter mass bound.
The restored version passed.

### What if Todd moves a frame early?

[CoastHands](CoastHands.antt) covers all 64 independent choices
of two neighbouring frames for six contact changes. Both stopped
results survive in each case. [FibreReport](FibreReport.antt)
prices the [original seven](FIBRE.md) with and without light loss.
[LightSpotReport](LightSpotReport.antt) permits an uneven optical
mixer over one whole cell on the [three long drives](GLARE.md).

All 1,227 build inputs matched. Inventory SHA-256 was
`f582f7410a88a64033017b08f9c9c230d553ae1ccee84da7cfcc0a9a52846251`.
The integrated check accepted all paths and proved `screen` and
`hands`. The isolated check rejected 27 altered propositions and
the executable refused 17 bad packets. The restored runs passed.
The independent replay checked the three original recordings and
six held-control drives, including the expected failure of the
30-site device at 1% extra light.

### How precisely timed must the accident be?

[CoastPulse.checked](CoastPulse.antt) connects a memory excursion
to [328 different winning loop visits](WINDOW.md) on the same drive.
It also recovers the original lower bound for clean runs.
[CoastForever](CoastForever.antt) prevents a later different score
at the loop without an intervening reset countdown or blank clock.

All 1,213 build inputs matched. Inventory SHA-256 was
`2196ce4f3c72bbe62138da8f31969f303539f544f1da4a280d7e0040f28c428b`.
The integrated check accepted all paths and proved `screen`.
The proof check rejected 22 altered claims and the executable refused
14 bad inputs to `window` and `line`. The original inputs passed.
Gopher2600 independently repeated the 328 starts, measured each
segment and checked 39,360 complete clocks after the finish.

### How close can Todd come to the line?

[Exactly on it](HUMAN.md). [CoastReport.checked](CoastReport.antt)
plays the same controls twice. A single change to the distance at
pass 295 turns 14.6626 into 5.5110. The second car stops at 24,832
and stays there for another 602,398 instructions. On a different
drive with reliable memory, 6.5130 needs just [nine optical
changes](GLYPHS.md#can-i-do-it-with-the-light-already-there).
[PrismReport](PrismReport.antt) checks the result from the light
emerging through the glass.

The integrated check accepted all paths and proved `screen`. All
1,201 build inputs matched. Inventory SHA-256 was
`9c4cd414d517ac9b9ddd5969a1f7ea63b9e51acbf2e566cc205a9978e1723421`.
The isolated proof check rejected fifteen changes to the finish,
band, wiring and detector. The executable accepted the six drives.
Gopher2600 independently reproduced all 120 stopped pictures on
each one. This includes the control with the same switch settings.

### How much of a stopped picture has to change?

[CheapScreen](CheapScreen.antt) joins the existing clock, lettering
and light models. The least cost is nine binary positions. If only
extra light is available under a fixed detector, the least cost is
20. A [single reflection](GLARE.md) can erase a leading seven from
75.51. Both readers check all 320 positions, including the blank.

The integrated check accepted all paths and proved `screen`. All
1,192 build inputs matched. Inventory SHA-256 was
`1bc57959a76baa5eb0038eb2a9b65fc7836e6ca90f373e9478c381603e003452`.
The proof check rejected eleven changes to the prices, clock,
geometry, transmission and readers. The `prices` executable rejected
incomplete and zero input and changed glyphs. Restoring the original
passed both `glyphs` and `prices`.

### Can Todd travel with the Atari?

[SkyFinish.checked](SkyFinish.antt) joins the clock and telescope
experiments to the settled display. [A freely falling cabin](BORROW.md)
meets the two-metre tidal budget at the third conjunction if the
other clock is small. A faithful telescope preserves the original
answer. Neither route changes a digit.

The integrated check accepted all paths and proved `screen`. All
1,181 build inputs matched. Inventory SHA-256 was
`c17acadb05766f33dc55f821afc960d250b1b19fd5e0eafda631b98fc64f3777`.
The isolated proof check rejected eight changes covering orbital
direction, spin, tides, mass, collection, path delay, aperture and
threshold calibration. Restoring the inputs passed.

### Can two identical clock crops belong to opposite sides of the line?

[CellReport.experiment](CellReport.antt) connects [two 150 fC
pulses](CELL.md) to [two timed executions](TWINS.md) from one
shared CPU and board state. [TwinReport.checked](TwinReport.antt)
proves a fair guess is optimal for the first player's clock mask
on picture 504. A different indicator in the last two writes of
each row is outside that mask. [RayLifetime](RayLifetime.antt)
also covers the 345 selected slots on the longer recording.
Their conditional probability over one age of the universe
is between 54.95917% and 54.95918%.

The first executable passed the ordinary checks and refused
the upset. I had assumed both clocks used gear 4. Checking the
actual strobes exposed glyph 12 on the second path. The revised
checker validates all 56 writes on each path including the
separate indicators. Both `timing` and `upset` proved. The latter
refused three altered control rows, zero controls, a zero
cartridge and two incomplete inputs. Restoring the input passed.
The 6,738,479-instruction witness proved the original 5.57 minimum
again. The separate search and the picture 1400 fault also passed.

Both dual replays agreed with the independent emulator on all
213,120 clock samples per run. They disagreed elsewhere on 12,848
samples per run. Both simulators found the same 69,264 positions
changed by the upset. The photo checker read all 549 numeric
strips in each film. It also refused all 320 single-position
changes to the test clock. The stand-alone certificate replay
still matched all 681,892 colour clocks.

All 1,176 build inputs matched. Inventory SHA-256 was
`4baf29fcc92a1fd197aedbdccd50924f6e3f0ace6f24c46c5b7a4bb5f32cae9e`.
The uncached native check covered 169,278 declarations in 1,207
modules in 52.59 s. One early control made success impossible
by demanding an empty log have length 56. The implication
still held. I replaced it with a duplicated check that lost
the stopped-state guarantee. All 86 final proof mutations,
10 implementation changes and 18 replay, input and report changes
failed their checks. Restored versions passed.

Stock build 705 s, CPU check 321 s (`all paths accepted`),
screen check 388 s (`screen: proved`).

### How many Ataris would it take?

[RayReport](RayReport.antt) links the special RAM bit to the
[clean single-event calculation](RAYS.md), including two response
curves, arbitrary dependence at fixed means, optimal uniform
intensity and repeated independent recordings. The verified
`Flipped` result uses 5,839,841 and 882,141 instructions.
[Two sweeps](../tools/strikes.py) gave 1 of 1,024 positive results
at picture 1400 and 345 of 1,620 for bit 1 of $BA. The rest were
misses on this tape. None timed out or returned a refused proof.

All 1,161 inputs matched. Inventory SHA-256 was
`f90e27e22ca8ff287d42d47fd79721de1520fcfe20433ebd15daddb292f1eb97`.
The uncached native check covered 169,162 declarations in 1,192
modules in 52.45 s. Two proposed controls changing million-step
run lengths ran into a resource limit. I replaced those with
a wrong unpacking and a wrong player. All 61 final controls
failed on their proof obligations and the originals passed.
Stock build 780 s, CPU check 329 s (`all paths accepted`),
screen check 435 s (`screen: proved`).

### Does the small rules proof speed up the whole screen check?

Three hyperfine runs of `dragster screen` on the pinned cartridge.
Each run included decimal conversion and container launch and
required `screen: proved`. Without warmup, the executable built at
`6b5e20d` took 464.186, 482.273 and 472.351 s. With the
[certificate](../tools/pocket/README.md) at `4c68c36` it took
453.221, 510.318 and 436.436 s. Ratio **1.01 ± 0.09** with other
work running. No clear change in wall time for this workload.

### How fast can we look for a floating wire?

[Search](ISLANDS.md#how-fast) on the same packed inputs.
Hash check and preparation 0.518 s, then one warmup and four
timed runs with hyperfine. For all 40 masks the scalar wall times
in seconds were 1,481.530, 1,457.370, 1,466.979 and 1,547.330.
The packed times were 4.72834, 4.72858, 4.72390 and 4.68144.
The machine was also doing other work and hyperfine flagged an
outlier on the packed runs. Keeping all four gives **315.61 ± 8.74×**.
The entire text reports matched, down to the 40 SHA-256 digests of
the hit maps. Both checked all 3,698,055,280 candidates and 42,344,066
accepted positions. This comparison excludes Rattle.

### Can the Atari check its own proof?

The [2K proof cartridge](../tools/pocket/README.md) checks the
limits and drives a winning route. [PocketVerdict](PocketVerdict.antt)
covers the CPU through entry to the display routine.
[PocketReceipt](PocketReceipt.antt) checks the reading of the
three pages under its display hypotheses. The separate linked
CPU and TIA replay matched all 681,892 colour clocks including
blanking. The game replay with the meter enabled also reproduced
the earlier files byte for byte, including all 213,120 score samples.

All 1,147 inputs matched. Inventory SHA-256 was
`851c2a34231f31caba81cd75078b5a1370732e07c873a96edeea3050020c851a`.
A native run with the proof cache disabled checked 169,023
declarations in 1,177 modules in 54.60 s. 60 execution and
48 display perturbations failed and both originals passed again.
The board check refused 25 damaged observations. The stock build
took 769 s, the CPU check 330 s (`all paths accepted`) and
the screen check 410 s (`screen: proved`).

### A ten-number proof of the minimum

[PocketProof.distance](../proofs/PocketProof.antt) permits a
different maximizing car each turn and still gets at most
24,816 after 166 turns. [PocketResult](../proofs/PocketResult.antt)
uses the existing winning tape and discharges the minimum at
build time in [the standard check](../src/lowest.rt). The old
search remains executable. The cartridge checks are unchanged.

All 1,123 inputs matched. Inventory SHA-256 was
`dbec56d6d51b007f4717479633657aa9fb916f290f0e80be80315acd865e8fb5`.
A native run without the proof cache checked 166,541 declarations
in 1,153 modules in 48.59 s. All 47 proof perturbations failed
and the original files passed again. The stock build took
711 s, the CPU check 321 s (`all paths accepted`) and
the screen check 461 s (`screen: proved`). An all-zero
image was refused. The independent `search` returned `proved`.
The separate [witness](../tools/lowest.sh) ran 6,738,479
instructions, used 48,523 replies and proved the minimum on
picture 1,614 in 359 s.

### Can the Atari hear itself?

[SoundReport](SoundReport.antt) follows the two TIA volume
registers out through eight pulldowns and back into the CPU
read condition. [SoundDuet](SoundDuet.antt) gives a bad supply
that can cross the threshold. [SoundPrice](SoundPrice.antt)
uses the separate replay histogram in [the mixer](MIXER.md).

All 1,115 inputs matched. Inventory SHA-256 was
`cf1e46706413bb2b94c6f0653b7de2be700798023dcae2d6b0efcacc80e16b42`.
An uncached native run checked 166,436 declarations in 1,142
modules in 51.85 s. All 58 proof perturbations failed, then the
restored files passed. The meter tests refused 46 malformed
records or altered proof inputs. A second cold run with metering
enabled gave the same keys, three raw captures, unmetered events
and 333 reference images byte for byte. The usual 213,120 clock
samples agreed. There were 12,848 differences outside the clocks.
The stock build took 703 s, the CPU check 333 s
(`all paths accepted`) and the screen check 451 s
(`screen: proved`).

### Where do I park the Atari near a black hole?

[HoleOrbit](HoleOrbit.antt) solves the circular clock equations.
[HoleLap](HoleLap.antt) rules out an earlier reunion.
[HoleWell](HoleWell.antt) checks the radial potential and
[HoleSupport](HoleSupport.antt) the cost of hovering.
[HoleReport](HoleReport.antt) applies the radius bound and a
separate [stationary pulse experiment](BLACKHOLE.md) to the
same crossing and scan.

All 1,097 inputs matched. Inventory SHA-256 was
`74067e972da5fa32fe1ace838a2469fe5db28c7f2b9906fa4149ff1c6b0cda89`.
An uncached native run checked 166,296 declarations in 1,124
modules in 50.94 s. A perturbation of the nominal solar parameter
survived the initial rounded interval. I added an independent
product identity and tightened the interval. All 56 controls
then failed, including a second revolution, nonzero radial
derivative, wrong sign of the clock shift and removal of the
logarithmic delay. The restored sources passed. The stock build
took 715 s, the CPU check 341 s (`all paths accepted`)
and the screen check 465 s (`screen: proved`).

### How fast do I have to drive past the Atari?

[WatchLimit](WatchLimit.antt) and [WatchLight](WatchLight.antt)
give different sharp [speed limits](WATCH.md) for a synchronized
watch and one triggered by arriving flashes. [WatchReport](WatchReport.antt)
applies the proper-time bound and the order of the impact events
to both receiver paths. [WatchDark](WatchDark.antt) uses the
timed run to separate the [receipt of the running 5.51](ECHO.md)
from the arrival of news of the finish.

All 1,086 inputs matched. Inventory SHA-256 was
`ceaacad7251b76ad92f13b759b2a36ccde2cb25d2aaba52d94a63530b08b04ed`.
An uncached native run checked 166,201 declarations in 1,113
modules in 51.33 s. All 62 mutations were rejected. These included
dropping the third dimension, changing the boost sign, reversing
a delay, raising the speed by 0.001 m/s, switching digits,
omitting the last sample and lowering the photon budget.
The restored sources passed. The timed replay passed and was
refused with all switches released. The stock build took 701 s,
the CPU check 336 s (`all paths accepted`) and the screen check
455 s (`screen: proved`).

### How hot does the clutch get?

[ClutchContact](ClutchContact.antt) follows the carry command to
a gear write for either player. [ClutchReport](ClutchReport.antt)
charges the first sample of the rotate to that operation.
[ClutchPrice](ClutchPrice.antt) compares [the three switch losses](CLUTCH.md)
with the energy incident on the decimal point in both receiver paths.
The rotating instruction window is a premise. The twelve clutch
writes and their initial A levels were checked in the private
recording. All 37 altered replay observations were rejected.

All 1,068 inputs matched. Inventory SHA-256 was
`2e76f5eec901429c1b2ec6466ad47f6bff50e47e9bf29a2f6a1dfb38ef08e60c`.
An uncached native run checked 166,051 declarations in 1,095
modules in 48.55 s. All 47 mutations were rejected. These included
swapping the two opcodes, changing the write address, moving the
strobe, adding one elementary charge, increasing either heat bound
by 0.01 fJ and narrowing the comparison to the dot. The restored
sources passed. The stock build took 694 s, the CPU check 330 s
(`all paths accepted`) and the screen check 451 s
(`screen: proved`).

### How does the Atari write a one by turning off a switch?

[ChargeBlock](ChargeBlock.antt) proves the packed search and the
electrical guard agree in both directions. In one [recording](ISLANDS.md)
all 1,731 matches for the four-terminal chain occurred during
577 right rotates. [RotateMemory](RotateMemory.antt) follows the
incoming carry through the switch network to the top bit of a RAM
cell for either value of that flag. It assumes the control window,
the address strobe and a valid electrical history.

All 1,056 inputs matched. Inventory SHA-256 was
`5e1dfc9dd6c2f54756e8e0bde38d707628287dbe5b14a6e44dec0bafe7f646dd`.
An uncached native run checked 165,959 declarations in 1,083 modules
in 46.28 s. All 43 mutations were rejected, including dropping
a boundary check, shifting the wrong bit across a gap, testing the
wrong side's previous level, reversing a control gate, changing
a storage node and using the wrong RAM bit. The restored sources
passed. The stock build took 693 s, the CPU check 329 s
(`all paths accepted`) and the screen check 447 s
(`screen: proved`).

### How big a telescope would I need on the Moon?

[AiryWave](AiryWave.antt) adds real and imaginary amplitudes across
a circular pupil. [AiryNull](AiryNull.antt) locates the first zero
of the resulting integral. [AiryReport](AiryReport.antt) applies
the [diffraction test](DIFFRACTION.md) to the ball and the paper
directly above it. The 4 mm pupil at five metres resolves that pair
in blue and misses in yellow. At three metres the centres of all
the landing spots clear the test. Two points at opposite edges of
neighbouring spots can fail in both colours.

All 1,045 inputs matched. Inventory SHA-256 was
`a91d5ea9f5260a1d9736f6c2ab07651bd56fe12441075abc8b87246fa65f97a1`.
An uncached native run checked 165,853 declarations in 1,072 modules
in 49.21 s. All 52 mutations were rejected. These included changing
the sign in the derivative, raising the lower bound on π, tightening
the root enclosure, changing each lunar diameter bound by 0.001 mm,
reversing the ink assignment and widening the beam. The restored
sources passed. The stock build took 671 s, the CPU check 314 s
(`all paths accepted`) and the screen check 428 s
(`screen: proved`).

### Can I see the score if I watch for a year from the Moon?

[PhotonReport](PhotonReport.antt) compares two last digits and
also gives a reader [the entire score film](PHOTONS.md). With
independent Poisson counters, known polarity and separate spots,
the 7 vs 1 test has error at most 10⁻⁸⁰ at three metres with unit
efficiency. The test patterns use both colours from the ball cell.
An actual qualifying display ending in either digit can take its
place in the experiment.

At 384,400 km even 605,491,200,000 positions have at least a 95%
chance of complete darkness. The bound on any randomized reader
also holds with arbitrary correlations and only the given means.
[PhotonSharp](PhotonSharp.antt) constructs a joint law attaining
the darkness bound for any list of means summing to at most one.

All 1,024 source inputs matched. Inventory SHA-256 was
`c0a6e3e05a8c827c69467cdcfc174d2f61e48e2606ec964210db717c17cf5b30`.
An uncached native run checked 165,676 declarations in 1,051
modules in 46.23 s. All 51 negative controls failed, including
a rate of 194 in the four-case exponential estimate, a swapped
mask, rejecting a zero count on a blank plate, an omitted coordinate,
reducing required efficiency, a 367-day year, and a 1 mm reduction
in the distance for the 20 km guarantee. Restoring the modules
passed. The stock build took 662 s, the CPU check 306 s
(`all paths accepted`) and the screen check 418 s
(`screen: proved`).

### How many photons get to the couch?

[PupilReport](PupilReport.antt) follows every permitted path
inside the spot through [a circular pupil](PUPIL.md). At three
metres the centre of the screen sends exactly 1/2,250,001 of
its light through that aperture. The off-axis decimal point
contributes 686 to 3,114 photon equivalents at the nominal
settings. Travel takes 10.0069 to 10.019 ns. The ideal light
meter can feed the photograph reader identical inputs at every
distance above three metres by adjusting gain. This part treats
light as continuously divisible.

All 1,000 inputs matched between host and builder. Inventory SHA-256
was `3a3167368f8f1be8d72c7125eac280403faba3d621c279236b2ffb0e40708ea0`.
The uncached native check accepted 165,469 declarations in 1,027
modules in 44.04 s. It rejected 47 changes including altered radial
measure, projection, steering, brightness, travel time, contrast,
detector gain and the one-count reduction of the upper bound.
The restored version passed. Stock Rattle built in 664 s.
The two independent runs gave `all paths accepted` in 308 s and
`screen: proved` in 419 s.

### Can a moving shutter turn a seven into a one?

[ShutterReport](ShutterReport.antt) gives both a successful one-bit
photograph and a [partial-exposure test](SHUTTER.md). Any roll angle,
trigger phase or shutter duration works for the exclusion. Six paper
positions suffice. A 1/4000 s exposure cannot catch impacts on both
end rows of the same column. Afterglow can still reach the film.
The argument assumes a single beam pass, matched power at repeated
levels, resolved spots and a common monotone response.

All 984 inputs matched. Inventory SHA-256 was
`aa825a26992ab3dff93a78df5e1b9d0756293ead34fae566fee18c434a6e5d0b`.
The uncached native check accepted 165,345 declarations in 1,011
modules in 45.22 s. It rejected 52 changes including a missing shape
constraint, a polarity reversal, wider timing errors, a 1 ns
increase in the claimed overlap bound and a 1 ns reduction of the
guaranteed global exposure. The restored version passed. Targeted
Rattle checks rejected both moving a reference and dropping the
second six-position check. Stock Rattle passed in 664 s, then
`all paths accepted` in 308 s and `screen: proved` in 420 s.
The original passed the new `glyphs` check. Seven negative cartridge
controls failed. The unrelated byte change, 27 reader cases, 320
single-position changes and 549 replay clocks gave the same results
as before.

### What can a photograph prove?

[PhotoAudit](PhotoAudit.antt) recovers all 320 positions from a
[registered photograph](PHOTO.md) using two references in the middle
cell, and [TypeProbe](TypeProbe.antt) distinguishes a quick reading
from a [complete match](GLYPHS.md). The new checks are separate
from the original `screen` obligations.

All 971 inputs matched. Inventory SHA-256 was
`faa068bb5b59acdcceb604d528034977433b21aeb532d395a9305b492675ef11`.
The uncached native check accepted 165,223 declarations in 998 modules
in 43.76 s. It rejected 35 camera and 16 font mutations. The restored
inputs passed. At 0.972 the detector's lower bound still passed by a
small margin, as expected from 0.972 × 0.988 = 0.960336. At 0.971
it failed. Targeted Rattle checks rejected 11 changes to the readers.
Omitting just pair 120 from the loop passed because equal blank glyphs
impose no distance obligation. Omitting 119 as well failed. A first
whole build caught a misplaced import in the loop invariants. After
moving the import, stock Rattle passed in 651 s. The CPU checker
returned `all paths accepted` in 316 s and the cartridge returned
`screen: proved` in 424 s.

The original also returned `glyphs: proved`. Six negative cartridge
controls failed and a change outside the font still passed. The
[reader tests](replay/photograph.py) passed all 27 cases and rejected
every one of the 320 single-position changes. The fresh [switch
replay](replay/README.md) matched all 549 ordinary clocks in the
reader, including four 5.51s. Gopher2600 agreed on all 213,120 score
samples including the GO strips. The 12,848 differences elsewhere
remain. The switch run took 743.76 s. SHA-256 of its `dual.bin` was
`64cfc1a802d1ca5748401a937977994675fa731bfbb060cb6aca5ea9c5866ef7`.

### What comes out of the glass?

[GlowRead](GlowRead.antt) recovers both the digits and the whole
shape from a [two-component light model](LIGHT.md). The shutter
can vary across the panel. The result accounts for flight times and
decay within the exposure. Light from outside the selected beam
intervals and the efficiency of a real phosphor need separate tests.

All 958 inputs matched. Inventory SHA-256 was
`ce85061423f2da6bd3026b04b10affae040b77a26a1a81617910bbf6c719d238`.
The uncached native check accepted 165,128 declarations in 988 modules.
It rejected 36 mutations including the direction of time, decay law,
wavelength, shutter edges, integration, dot, threshold, recovered
digits and lower bound. The restoration passed. Stock Rattle passed
in 669 s. The CPU checker returned `all paths accepted` in 320 s
and the original cartridge returned `screen: proved` in 405 s.

### How many electrons draw the time?

[TubeLab](TubeLab.antt) connects the same CPU history, owner and
finish to an experiment on any selected picture. At the [specified
calibration](ELECTRONS.md), [BeamReport](BeamReport.antt) separates
the six dot positions from the six next door by at least 35 million
electron equivalents and 71 nJ. The integral covers the 100 ns gate
at each position. A real tube needs its own current calibration.

The clean build used 943 inputs. Inventory SHA-256 was
`589b44964a87f34fd144d2c0eada0a53fa7a6757bd94262ba8f1ea0c547755d5`.
The uncached native check accepted 164,998 declarations in 973 modules.
It rejected 29 mutations including the current law, tolerances,
position, palette direction, exposure duration, number of points,
clock and lane. The restoration passed. Stock Rattle passed in
659 s. The CPU checker returned `all paths accepted` in 305 s
and the original cartridge returned `screen: proved` in 415 s.

### Can every electron get there?

[BeamScan](BeamScan.antt) builds a [complete flight](BEAM.md) for
every score position and every real time in its exposure interval.
[BeamTube](BeamTube.antt) also bounds all solutions meeting the
specified entry, field and exit conditions. The magnetic field may
change between electrons. The specified fields, spot, sweep and
voltage tolerances await physical tests.

The clean build included 936 inputs with inventory SHA-256
`014202bb23e96d91b43adb0fa8a3d0ff340addd84acb9dee0a349ce7bdc49465`.
The native checker accepted 164,918 declarations in 966 modules
without a cache. It rejected 29 mutations including the force
sign, free-flight distance, incoming energy, dwell time, orientation,
field tolerance, spot size and start index. The restored files passed.
Stock Rattle passed in 659 s. The CPU checker returned
`all paths accepted` in 304 s and the original cartridge returned
`screen: proved` in 377 s.

### Can a receiver undo its own noise?

[TubePicture.every](TubePicture.antt) connects [all 320 score
samples](RASTER.md) to the particular owner, timer reload and
crossing. [TubeContrast.recover](TubeContrast.antt) reconstructs the
original mixer level independently at each of those positions for
any receiver trim. [TubeReader](TubeReader.antt) classifies foreground
without assuming the polarity of the display. The physical duration
and transfer of these levels are separate questions.

The uncached native check accepted 164,722 declarations in 948 modules.
It rejected 26 mutations, including the wrong digit, lane, polarity,
dot, release, previous tap or threshold. The restored files passed.
All 918 generated inputs matched in the two environments. The
inventory SHA-256 was
`56d00c156a29ab80ecf696687ac69384cd7b85271cc81ab247cd2da5dc5ed034`.
Stock Rattle passed in 650 s. The CPU checker returned
`all paths accepted` in 304 s and the original cartridge returned
`screen: proved` in 414 s.

### How long can the CPU wait?

[ChargeWitness.checked](ChargeWitness.antt) constructs continuous
pulses satisfying the electrical conditions for every sampled solution
with a [synthetic set of components](CHARGE.md#an-example-with-units).
[ChargeControl.force](ChargeControl.antt) rules out escaping a test
by changing the current data pins. [ChargeExperiment](ChargeExperiment.antt)
checks a loaded pair, an impossible low read and a disconnected pin.
[ChargeThreshold](ChargeThreshold.antt) constructs two real threshold
times on that pair, each within a picosecond. [ChargeTolerance](ChargeTolerance.antt)
separately finds the sharp error limit of a layout estimate.

The uncached native check accepted 164,656 declarations in 942 modules.
It rejected 25 mutations, including changing the load or gate, relaxing
the error limit, moving either picosecond boundary and spending an
extra time unit of charge. The restored files passed.

All 912 generated inputs matched. Inventory SHA-256 was
`9d7854380a5542f8af75047b867c0162125d738d870a7e8781a8d0e284d716f3`.
The stock build took 666 seconds. The CPU reported `all paths accepted`
in 303 seconds and the cartridge reported `screen: proved` in 415.
The checks ran together.

### When can the CPU read a floating bit?

[ChargeCircuit.every](ChargeCircuit.antt) replaces the sampled CPU's
`Loads` premise with a [continuous electrical model](CHARGE.md).
It retains both effective reset orders and the ordinary startup,
drive and storage laws. After sample 103 relative to effective reset,
the 16 ALU inputs share two buses per lane. An isolated loaded group
may contain two, three or four terminals.

[ChargeWindow.window](ChargeWindow.antt) proves a voltage bound at
**every real time** in the read interval. It uses the actual connected
subset, a capacitance bound for each terminal, internal currents,
signed external disturbances, precharge and the sampling aperture.
[ChargeSense.loads](ChargeSense.antt) handles the comparator error
and supplies the old digital decision. Physical measurements are still
needed to justify the new hypotheses on silicon.

The uncached native check accepted 164,529 declarations in 930 modules.
It rejected 23 mutations, including reversing a current, removing the
central conductance bound, sampling before the aperture, and charging
leakage only until its start. The restored files passed.

The 900 generated inputs matched before and after the stock run.
Inventory SHA-256 was
`b7e435661d819fa2a3ab1a4dbb709b2e7e4f9384682054d7e298d62be09894f0`.
The build took 646 seconds. The CPU reported `all paths accepted`
in 304 seconds and the cartridge reported `screen: proved` in 413.
The checks ran together.

### Which turn crossed the line

[FinishPicture.every](FinishPicture.antt) starts with the same chip,
board and CPU equations as `FinishScreen.every`. Its `checked` form
constructs both chips. For either lane, a qualified numeric reading
now identifies a unique pair of consecutive visits to the main loop
that account for the result. Every clean recorded finish at a timer
reload also has such a reading. Both statements cover the direct
signal and every receiver trim.

* [FinishTurn.Cross](FinishTurn.antt) puts the car on opposite sides
  of the line. It travels exactly its previous speed, stops with
  distance high byte `$61` and advances the clock by 334 ten-thousandths
  for a total of at least 167 ticks.
* [FinishStep](FinishStep.antt) handles Reset, Select, sleep, the
  countdown and the parked car. [FinishTrace](FinishTrace.antt)
  works backwards from the picture. At each subsequent loop visit
  through that picture, the two distance bytes, three clock bytes and
  disqualification flag stay fixed. A new race can have a later
  finish. There is no claim about transient writes between visits.
* [FinishVisits.Evidence](FinishVisits.antt) uses the run's instruction
  indices and strictly increasing bus times, with RAM reconstructed
  from the original CPU pins. The crossing precedes the exact reload
  for this draw. [FinishHistory](FinishHistory.antt) needs no future
  instruction reaching the loop and no later VSYNC.

The uncached native check accepted 163,026 declarations in 841 modules.
It rejected 15 changes, including allowing any earlier draw instead
of the exact reload, switching the active lane, omitting the first
post-crossing visit, and changing the speed, tick or finish line.
The restored files passed. The 891 generated build inputs matched
before and after the stock run. Inventory SHA-256 was
`1f6806aa97569532562e6d25f7086a95a70f22e6bfe92171941635b2d01e4600`.
The build took 642 seconds. The CPU reported `all paths accepted`
in 278 seconds and the cartridge reported `screen: proved` in 413.
The checks ran together.

The compiler tree matched all 59,151 source files and links at
[Rattle 3237c14](https://github.com/anthropics/rattle/tree/3237c1496bb7566637d2bacf51c67d8c984d4e56).
The prebuilt compiler had SHA-256
`f33002fbf311d44a0c1d4df229dbcbed5bdb06e401a992fb12f615fdc35747e0`.
The source comparison does not establish binary provenance.
The [two netlists](README.md) were clean at the listed revisions.
The cartridge SHA-1 was `944c52de85464070a946813b050518977750e939`
and the CPU certificate SHA-256 was
`88a763778f9e863eb1df10da9ca5a0ae47b99e103a2e5646e68d5875a730d7b3`.

### Which lane owns the reading

[FinishScreen.checked](FinishScreen.antt) and `every` extend the
constructed and arbitrary solutions below. [ScreenRows](ScreenRows.antt)
links a score row to its WSYNC write, the stalls, byte 42 at that
write, and the first following timer reload on the original CPU
pins. Every reload and each clean completed lane have a unique such
row. The proof includes a final picture with no subsequent VSYNC.

* [ScreenIdentity.unique](ScreenIdentity.antt) determines the lane
  and reload from the row time alone, before checking either car or
  decoding the signal. A numeric row has no competing decoding whose
  active samples overlap it. A blank row has no recorded time. It
  rules out a candidate number if any of that candidate's centre
  samples on lines 5 through 7 falls in the row.
* [ScreenTest.actual](ScreenTest.antt) starts with any sample, any
  candidate reload, a number and the finite qualification test.
  It proves that the sample is exactly the selected row end, the
  reload is the first after it, and the clean completed car is off
  with the displayed time of at least 557 hundredths. The converse
  selection works for blank rows too.
* [ScreenAgreement](ScreenAgreement.antt) proves agreement of the
  terminal decoder and every [receiver setting](ReceiverTrim.antt)
  on the same selected row. This includes agreement on blanks.

The clean export matched all 885 stock inputs, with inventory SHA-256
`6c0b2c9fe644387709313de0e412ff2c176fb09228630ff82fe9405e4397d7aa`.
The uncached native check accepted 163,186 declarations in 859
modules. It rejected 20 mutations including changing the lane, row
time, disqualification flag and bound. The restored proof passed.
Stock Rattle built in 746 seconds. The CPU checker returned
`all paths accepted` in 361 seconds and the original cartridge
returned `screen: proved` in 456 seconds.

### Constructing both chips

[FinishLaw.checked](FinishLaw.antt) takes the two executable
postconditions and constructs both chip histories, their connections
and the race result for every pair of raw sources and release delay.
It proves that the sub-5.57 finish test always returns false.
[FinishLaw.every](FinishLaw.antt) gives the result on **any** joint
solution of the switch and board equations. The proof uses
[CpuBoard.prior](CpuBoard.antt) to recover the complete solution at
every node and sample. It does not require the physical chips to use
the constructor's choice of internal charge or feedback resolution.

* [CpuDrive](CpuDrive.antt) tests the proposed startup through a
  bounded window. [CpuPrime](CpuPrime.antt) supplies a valid startup
  for the same external inputs if that test fails. A successful trial
  can continue until [CpuFollow](CpuFollow.antt) needs to take over.
  [CpuRecovery](CpuRecovery.antt) derives the needed control and
  decimal conditions from the preceding cycles. [CpuInduction](CpuInduction.antt)
  covers the case where the proposed history never needs repair.
* [CpuTick](CpuTick.antt) constructs both phases, including the ALU,
  isolated nodes, feedback, priority and the sixteen input captures.
  [DataLive](DataLive.antt) connects memory and propagates each
  corrected row. [CpuBoard.restore](CpuBoard.antt) preserves both
  mounted histories from the preceding theorem by reinserting those
  histories as sources. A raw suggestion on an overwritten pin need
  not produce the same internal choices.
* [CpuOrigins](CpuOrigins.antt) traces the external contacts to the
  original sources. From sample 38 after effective release, the eight
  data inputs on high-phase peripheral reads and read stalls come
  from the unmodified source. Before that, the output enable matters.
  Peripheral data are arbitrary. The model permits more byte histories
  than a particular TIA or RIOT might produce.
* [CpuWindow](CpuWindow.antt) bounds the inputs needed for output
  through sample `n`. For `m = max(delay + 615, n + 15)`, CPU sources
  through `m` and TIA sources through `m + 1` suffice. This is finite
  lookahead. The construction makes no claim of online causality.

The clean export matched all 878 stock inputs. Its manifest SHA-256 is
`14cea36c502f36353b9d83a6f0752ee0630e4a7838c8c728a29373c122f2bff4`.
The checked cards have SHA-256
`88a763778f9e863eb1df10da9ca5a0ae47b99e103a2e5646e68d5875a730d7b3`.
The uncached native check accepted 163,144 declarations in 852
modules. All 26 changes to the switch, continuation and finish
proofs were rejected, as were nine additional changes to the
lookahead, pin origins and combined result. These included a shorter
startup check, reversed phase selection, switching lanes and changing
557 to 558. Stock Rattle built in 645 seconds. The CPU checker returned
`all paths accepted` in 401 seconds. On the original 2,048-byte cartridge
the display checker returned `screen: proved` in 495 seconds.

### Constructing the video chip

[TiaBoard.mounted](TiaBoard.antt) supplies the TIA switch law and all
board connections for arbitrary raw sources and release delay. It
uses no CPU law. At `3372b31` this left only the CPU argument
besides the eight checked obligations.

* The generated equations are checked in both directions against
  the 2,660 nodes and 4,535 switches. [TiaSolve](TiaSolve.antt)
  uses the checked 108-step bound on propagation. Feedback through
  horizontal sync and audio is handled separately.
* [TiaHistory](TiaHistory.antt) tries the 13 feedback choices per
  sample through sample 30. A valid prefix with settled audio phases
  continues by induction. If that finite check fails, the total
  [constructor](TiaTotal.antt) starts from the same external signals
  with [internal audio charges](TiaAudio.antt) initialized as needed.
  Neither branch tests a race, a CPU instruction or an infinite run.
* [TiaAudioPulses.acquired](TiaAudioPulses.antt) proves the needed
  audio property at sample 30 on every previously admitted joint run.
  [TiaBoard.prior](TiaBoard.antt) recovers both chip histories at
  **every node and sample**. `same-sources` and `before-release`
  also recover them starting from the very same unmounted inputs,
  including runs under the older latch rule. This covers both reset
  orders and arbitrary extra delay.
* The two trigger contacts and four paddle inputs are preserved as
  wired. Peripheral bytes sampled by the CPU still range freely.
  The proof does not identify those bytes with the TIA read drivers.

A clean staged export matched all 714 stock inputs and the checker
cards. The input manifest SHA-256 is
`557d192ace30c3f019a2781997f7c2cf1af4e3e7d9da039766356e61de5f3bb6`.
Negative controls included omitting node 2371, shortening the bound to
107, shifting the join by a sample, reversing the fallback, changing an
audio seed, swapping trigger contacts, shifting a read, substituting the
unmounted CPU source and changing a lane in the final proof.
The clean native check accepted 160,475 declarations in 688 modules.
Stock Rattle built the same 714 inputs in 620 seconds. Using the
original 2,048-byte cartridge, the 190-path checker returned
`all paths accepted` in 310 seconds and the display checker returned
`screen: proved` in 419 seconds.

### Joint release of TIA latches

At `d64fc46` both chip arguments remained. [TiaStorage.relax](TiaStorage.antt)
shows that the new TIA rule admits **every** history admitted by the
previous rule. Both members of each of the 121 reciprocal pairs use
the same guard. If neither side was high at the previous sample,
there is no high side to preserve. Both static discharge equations
and every conducting contact remain in force.

[TiaTrigger](TiaTrigger.antt) proves why this matters. On either
trigger, letting go just as VBLANK bit 6 rises can release both sides
of a low latch together. The old rule denies every resolution. The
module checks two consistent sets of external pad levels for the two
writes and proves that no old chip history can realize that sequence.
It checks both local resolutions on **each** revised trigger latch.
This is a test of the chip model. No claim is made that the cartridge
can issue this sequence. No restriction on its writes is needed.

The clock, WSYNC, player and ball proofs use earlier electrical facts
where they previously relied on unconditional retention. When
[TiaClock.laws](TiaClock.antt) needs the PHI2 return delay, it comes
from the existing cable. [OscillatorLimit.ceiling](OscillatorLimit.antt)
retains its standalone statement.

Across eight 801-sample simulation runs the unmodified TIA matched
the recording at all 2,660 nodes. In the six stimulus runs the latch
resolved to 10 or 01 according to input order, with no violation of
the new rule. Native negative controls rejected the old hold, both
invalid resolutions, altered timing and missing electrical evidence.
The clean stock export has 691 inputs and SHA-256 manifest
`c9b9fe849979f8dc843f510cdec2ee9fa9a0e7e6a7586554ceacc019b60466f5`.
Stock Rattle built it in 564 seconds. On the original cartridge the
CPU checker returned `all paths accepted` in 381 seconds and the
display checker returned `screen: proved` in 478 seconds.

### Where the other arguments went

The seven checked cartridge arguments are `Bound`, `Lift`, `Fastest 167`,
`Stages × Kernel`, `Font`, `Program` and `Hardware`. The separate
[total CPU checker](../driver/src/lib.rt) supplies the eighth checked
argument [Certified](../driver/specs/Lib.antt). There are 8 outer
proof inputs in all, with no extra nested hardware family. The two
binaries must both accept. The three conditions on `i`, `n` and their
program counters select a frame in the indexed theorem.

The CPU certificate checks the packing against the same switch
network, all 190 paths for 151 documented opcodes and the template
row that starts the induction. [EngineBneBoard](EngineBneBoard.antt)
connects the last clearing-loop branch to this relation. The proof
now constructs `R` at instruction 1,028, `HeldRetain` and `HeldActive`,
including arbitrary lengths of the allowed ready stalls. None of
the three is an argument to the cold theorem. Opcode coverage uses
the program proof to exclude undocumented instructions. The check
does not select the opcodes by replaying a race.

The running CPU uses 1,319 storage sites and 1,234 explicit checks
of stored feedback at 197 sites. VCC follows from the switch graph.
VSS comes from board wiring. The full switch law starts 36 samples
after effective reset release. Priority starts at sample 103 after that
release. Hardware correspondence is open. A successful checker cannot
justify a false switching rule.

The identity of the dump, netlist extraction, physical interpretation
of pins and samples, receiver model, checker toolchain, executable
input and verdict reporting remain trusted.

### Earlier revisions

The sections below describe the arguments at the time of each change.
The count at the top records the current signature.

#### Direct finish test, TIA storage and ALU loads

This version keeps both open arguments. It changes three things.

* [RaceResult](RaceResult.antt) adds a finite Boolean test to
  `cold-television`. At every TV sample and every candidate reload,
  the test for a legitimate displayed finish below 5.57 returns false.
  It takes the lane from the byte the cartridge wrote to RAM. `correct`
  ties each accepted row to that lane's record, and `complete` shows
  the test selects every qualifying row covered by `Observe`.
* The TIA argument is now `TiaSites.Physical`, generated by
  [tia-storage.py](../tools/tia-storage.py). It asks for one static rule
  on literal transistors plus retention at 711 storage sites, 298
  isolated, 242 reciprocal and 171 returning. `chip` and `include`
  convert to and from the old `Chip` rule on the same history. **The two
  are equivalent**, so this inherits the defect recorded in NEXT.md.
* [PrechargeLoads](PrechargeLoads.antt) limits the CPU's charge rule to
  components that stay on the 16 SB and IDB lines and their 16 ALU input
  terminals. The earlier rule implies the new one. Charge on any other
  component gets no priority.

Type-correct negative controls were rejected at proof checking, 24 for the
finish test, 25 for the TIA storage and 22 for the ALU loads. Two more
trials failed on unimported operators and are not counted.

On 2026-12-28 an export of the staged sources reproduced all 690 stock
inputs, manifest SHA-256
`396ab7ad097d59fe52818401c96a3751e9dddc453f138fa7c9c286aedbd8ba90`.
The stock build took 1,026 s, `all paths accepted` 384 s and
`screen: proved` 443 s on the original 2,048-byte cartridge.

### Feedback and precharged data buses

[KeeperAcquire](KeeperAcquire.antt) recovers all 1,526 previous feedback
clauses and has an inverse on the same histories. [KeeperStudy](KeeperStudy.antt)
recovers 278 clauses from the current sample. [KeeperPrior](KeeperPrior.antt)
uses the previous static levels for another 14, including the first
sample governed by the running rule. Both reset orders and the sixteen
input capture cells are covered. The remaining checks may still overlap.
A transition of RDY between the external strobe and an internal closure
can violate a remaining guard at node 865 in an isolated CPU experiment.
Reachability with the coupled TIA and the physical timing of that edge
are open.

[EngineUnified](../unified/lemmas/EngineUnified.antt) derives the new
priority rule from the old one. Only an already high SB or IDB terminal
can initiate the rule. All connected heavy lines must have stored high.
It now also requires every connected node to be one of the 32 terminals
in [PrechargeLoads](PrechargeLoads.antt).
[PrechargePhase](PrechargePhase.antt) checks each direct switch to VCC
and removes priority when 943 is on. [PrechargeExamples](PrechargeExamples.antt)
gives local counterexamples to the former low-level and address-bus rules
on the pinned network. These examples concern individual components.
A separate simulation around sample 724 admitted an SB0 and ALUA0
discharge under static, retention and keeper rules alone. A real voltage
comparison is still needed to justify preferred high levels.

The independent audit found all 32 direct contacts gated by 943 among
3,510 raw transistors. Removing every priority trigger broke 27 of the
190 instruction paths. Omitting any one of the 16 remaining triggers
broke 8 to 16 of those 27. Restoring them passed all paths in 8.319 s
in the development checker. A three-run parallel benchmark took
9.730 ± 1.268 s. The native checker rejected all 34 final proof
mutations and accepted the restored sources without its cache.

On 2026-12-28 an export of the staged sources reproduced the 677
stock inputs and CPU cards byte for byte. The stock build completed
in 1,030 s, followed by `all paths accepted` in 414 s and
`screen: proved` in 483 s with the original 2,048-byte cartridge.
This changes neither the number of chip arguments nor the trust
boundary of the switching model.

### Continuous receiver and shared lane evidence

[Broadcast](Broadcast.antt) takes an initial machine, raw node sources
and release delay. With the two chip laws and the checked arguments it
returns both of the following.

* For the full direct voltage stream, [VoltageObserve](VoltageObserve.antt)
  ties a legitimate displayed result to the same lane's record at
  the first subsequent timer reload, including the exact division into
  hundredths and the lower bound of 557. The row marker and finish
  checks distinguish a legitimate result from the running timer,
  disqualification or an off-strip number. The receiver supplies
  neither the lane nor the time. [VoltageSignal](VoltageSignal.antt)
  proves sample-by-sample equality to the circuit mixer. The proof
  represents that signal exactly in the old filter using gain 126
  and an offset calculated from consecutive raw samples.
* The indexed statement returns the unfiltered frame and, for
  every stream of receiver switch positions, the filtered frame.
  [ColdRun](ColdRun.antt) and [FilterBroadcast](FilterBroadcast.antt)
  prove equality of the draw and reload selections and both lane
  witnesses. Each frame includes both sampled and physical CPU
  conclusions. The switch positions may vary at every sample.

[ReceiverTrim](ReceiverTrim.antt) supplies a two-tap reference receiver.
Its ten switches cannot alter the beam, the synchronization history or
the lane selection. Its `covers` and `waveform` theorems recover every
previously allowed gain and noise stream. One extra setting at two
successive sync levels of 24 gives 28, above the previous maximum of
27. [ReceiverRange](ReceiverRange.antt) proves that eight reference
tests are necessary and sufficient for the two scalar error ranges.
The first permits seven levels of error on either side. The second
permits six below and five above on the visible range.

The original bounded statement remains as `bounded-television`.
For other filters, `marked-television` needs only the local margins
in [FilterMargin](FilterMargin.antt). An arbitrary ADC stream still
needs calibration to identify a genuine reading. The transfer
function of an unspecified television is outside this construction.

The final 68 negative controls failed at proof checking. This included
an attempted change of the lane witnesses between pictures. In a
separate trial, exchanging which equivalent switch drove a reference
tap preserved the arithmetic limits. Driving both taps from one gate
failed. The clean native run admitted 153,648 declarations in 644
modules. Stock Rattle built both targets in 699.253 seconds on
2026-12-28. The original cartridge returned `screen: proved` in
487 seconds. An export of the index reproduced all 670 inputs
with manifest SHA-256
`eaf8ab8070cb278c96a201d8c10a284502ea61a9f8bbf20c94cc69f082f6e059`.
The CPU checker and complete input matched the accepted pair.

### Board construction and its inverse

[BoardSocket](BoardSocket.antt) proves `mounted` for every pair of raw
node sources and every delay, with no chip premise. It supplies
`Alternates`, `Wiring`, `Pulse` and `MemoryPins`. Its inverse
`all-histories` returns equality of **both complete node streams** on
any old board history. This includes sample zero, unobserved nodes,
all read stalls, writes, and the time before the vector. The chip laws
apply to the connected terminals. The previous interface remains
available as `contact-television` and `contact-readings`.

* [BoardOutput](BoardOutput.antt) and [BoardInput](BoardInput.antt)
  construct the clock, strobes, straps, data and feedback. The six
  controller inputs are identical to their source at every sample by
  [BoardPorts](BoardPorts.antt). There is no controller schedule.
* [BoardTiming](BoardTiming.antt) determines the release threshold
  by sample 26 at the latest and at least 16 samples before release.
  [BoardCausal](BoardCausal.antt) proves the output at a sample only
  uses the sources through that sample and the following PHI2 level
  at CPU node 421, needed to recognize a closing edge.
* [SocketCells](SocketCells.antt) selects A0 through A10 on accepted
  cartridge reads from effective release plus 42. Eight cells per RAM
  row retain individual write bits. Read pads remain free until all
  128 rows have a write. [SocketExamples](SocketExamples.antt) checks
  overwrite, omission and writing with RDY low. The earlier interface
  makes no claim about analog retention or unstrobbed pad values.

All 77 negative controls were rejected. The clean native run admitted
153,551 declarations in 633 modules. Stock Rattle built both targets
in 670.693 seconds on 2026-12-28. The original cartridge returned
`screen: proved` in 521 seconds. A clean export of the index
reproduced all 659 inputs with manifest SHA-256
`61a5f39500c12c85ae58724065036c00cb3b98d84d7e493d74e824e80e691329`.
The complete CPU input and executable matched the accepted pair.

### Reset, memory and receiver at the public theorem

[Broadcast](Broadcast.antt) exposes direct and filtered frame conclusions
and the separate arbitrary-stream `cold-readings`. [ColdRun](ColdRun.antt) retains the ordinary
startup proof. [ReleaseLatch](ReleaseLatch.antt) verifies the five
affected nodes against the switch table. If RES arrives immediately
before PHI2 closes, [ReleaseHistory](ReleaseHistory.antt) selects the
earlier acquisition by the sampled latch. [OneClock](OneClock.antt)
covers the minimum delay even when that moves both vector reads one
cycle earlier. It uses the real first line at phase 45. The value 75
is a residue in the startup phase table and introduces no CPU cycles.

[ReleaseScreen](ReleaseScreen.antt) quantifies over each receiver
stream and each qualified lane. The local match and row marker
identify a decoded display. A completed, non-disqualified record in
that lane determines the time and the bound of 557 hundredths.
[CableRead](CableRead.antt) proves inclusion of the bounded receiver.
[CableNoise](CableNoise.antt) tests the need for calibration with a
synthetic signal. Its display is no evidence of a legitimate race.

### Timing of the controller and clock

At sample 3,089,608 a simulated INPT4 transition at PHI2 fall
defeated two keepers and the retention rule at node 1690. The two
input paths can also capture different values. The new theorem
allows either internal bit on each path during an accepted peripheral
read. It checks the phase, output drivers and masking in [InputPhase](InputPhase.antt).
Only the 16 local input latches have a different rule, only at a
qualifying closing edge. A split requires the decode path to stay
masked until the next opening. Priority and the other switch rules
are unchanged. No change is made to writes or to cartridge or RAM reads.

[InputStep](InputStep.antt) uses the captured data bits to construct
an ordinary CPU history. [InputBoard](InputBoard.antt) proves equality
of its read addresses and observable states with the original. Both
screen conclusions also hold on the original contacts, with the
same frame and the same two race records. [InputLimit](InputLimit.antt)
includes every previous input without changing its history. It proves
that sample 545 suffices for the acquisition threshold on either
clock orientation. This upper bound does not prescribe the actual
release time.

The controller tests covered 3,182 RIOT port cases, 2,400 TIA cases,
1,366 timer contexts and 510 simultaneous changes. All 7,458 passed
the revised test. Six longer changes covered 25,468 stalled edges.
Of 2,880 cold-start trials, 2,460 met the simulation checks, including
1,230 with SO high. The other 420 are excluded from those counts.
These are finite timing experiments. They do not establish which
internal delays the physical chip permits. In particular, a different
order of internal switching can allow precharge before the pass
gate shuts. The circuit premise still needs physical justification.

The 61 type-correct negative controls were rejected, including a
wrong data source for each of the eight input channels. A clean
native run admitted 153,363 declarations in 623 modules. On
2026-12-28 the stock build took 655.619 seconds and the original
cartridge returned `screen: proved` in 495 seconds. A clean export
of the index reproduced all 649 checked inputs, manifest SHA-256
`958ca6e5961760a157fca8a586b872e5f1d7d90950e809d90e196aba0037024f`.
The CPU checker and complete certificate were byte-identical to
the accepted pair and reused that result.

### Earlier reset acceptance

The 29 paired reset tests differed only in 159, 312, 854, 975 and 995
at the preceding sample. Twenty used the minimum allowed delay.
The timing check independently decoded both vector reads and the
first opcode in 76 runs. All 38 reset mutations and all 14 public
interface mutations were rejected. The restored native run checked
602 modules with an empty cache.

On 2026-12-28 the integrated stock build took 704.023 seconds and
the original cartridge returned `screen: proved` in 515 seconds. A
clean export of the index reproduced the 628 checked inputs with
manifest SHA-256
`f1964156f3cb8064e989fd6119bcbc105c3ac1d942c9a82c702d4eabc143570e`.
The CPU checker and certificate were byte-identical to the successful
run below. The last build reused that result. The previous staged
reset build also ran the complete CPU checker and accepted all paths.

### Acceptance of the CPU proof

On 2026-12-28 the stock build of both targets took 937.763 seconds.
The full CPU checker printed `all paths accepted` in 298 seconds.
The original 2,048-byte cartridge printed `screen: proved` in 422
seconds. The same CPU executable rejected 19 altered certificates
and accepted the restored input. Regeneration from the staged files
reproduced the certificate and all 602 stock inputs byte for byte.

- SHA-256 of sorted input manifest `80d058bcd73f15ea92379a80b42238f154d48f4511f62b350c1f7993d4578ff8`
- Certificate `88a763778f9e863eb1df10da9ca5a0ae47b99e103a2e5646e68d5875a730d7b3`
- CPU executable `ebee6f93e844723aa29d7cd850ddeed0f41996a794c497d6f46ce40e68e16c03`
- Screen executable `dfc73852e6d2aaa563e70ec57056efe476181f472c4d692f77d80acdcea0e65f`

### Earlier reductions

The board laws now derive the reset contacts of the old `ResetTrace`.
`Carry`, `FirstBall` and `StoredBall` became `BallCell`, and
`StoreContacts` is now derived. One rule on the register switches
replaces `ColourCells`, `MissileBanks`, `FieldCells`, `FieldCircuit`, `Mixer`,
`BallWires`, `Players` and `PositionCircuit`. The clearing loop and last
ball launch now supply `BallSeed`. The register rule also derives
`ColourCircuit` and `BallCell`. The pad switch rule derives `Gates`, `Video` and the
internal WSYNC feedback. The physical RDY contact remains in `Wiring`.
The entry bus cycles and previous read pins give the initial quiet
interval and both waits, including the boundary where a strobe is
masked at the first low sample. One continuous CPU switch law now supplies
`IndexHold`, `ZeroCells` and `IndexedCells`, including the address and
the first store path. The same law supplies both reset-vector reads, the initial
fetch and the first four instructions. It also proves the clearing
loop through the last untaken branch, including waits at both
WSYNC stores. This uses 178 storage sites and 854 guarded keeper
clauses. The switch rule remains a physical assumption. The socket follows from individual cartridge and RAM contacts
starting with the raw samples. RAM reads before the first write to each row are arbitrary. The reset network
now follows from the switch law and 15 high samples at the external
reset pin. The board and reset waveform supply those samples. `Powered` applies to consecutive
samples from the initial snapshot. It gives the former `Power`
premise and the running read circuit. Both chip laws
start at raw sample zero. A single contact table for the entire board
supplies the clock leads, power, interrupts, select pins, RDY and bus
connections. `Pulse` fixes the external reset pin after sample zero. Its rise may
be at any sample from `earliest-reset` onward. This still requires a
minimum low duration. The raw offset is unrestricted above that threshold.
An early RSYNC write can delay clock acquisition. The proof now
computes that offset from the raw pads and derives the later quiet
interval from both chips, including the skipped transitions.
The read proof uses a guarded keeper
on node 1373 only when advancing or fetching. The same switch network
supplies the instruction decoder, interrupt and reset circuitry and
the eight data lanes. The board and reset waveform
derive all three external inputs at the running clock samples. A single TIA network
from the initial snapshot proves the gated clock and both
`PadSwitches` and `RegisterSwitches`, including the shift to the
beam epoch after any number of reset clocks. The external oscillator,
board conductors and reset waveform still need justification.

The conditions `k ≤ n`, `pc k ≡ TOP`, `pc n ≡ 0xF226` select a frame.
The stronger `cold-receiver` result needs no PC or instruction index.
It ties each physical score-row marker to its first later timer reload
and finds a unique marker for each completed, non-disqualified lane
at each reload. Only a qualifying lane supplies the strip result.
The stronger `cold-decoded` result computes the strip setup from
the physical writes. It classifies an arbitrary calibrated number
relative to every qualifying strip. If the detector matches, the
selected lane has finished without disqualification and the counted
hardware and reception laws hold, its time is at least 557 and agrees
with the reading.
Off-strip numbers are not automatically finishes. The older decoder
also uses `Active`, the calibrated decoder does not. Both visible branches
derive `Recorded`. The calibrated blank branch excludes it. The legacy
first-read implication in `Frame` keeps its original type.
The cold proof derives the access used by that read from the switches.
These conditions cannot be discarded by hiding them under a definition.
The physical interpretation of the switch data, pins and received signal
and the identity of the dump remain external.

The target is a lower bound of 557 hundredths for a **displayed finish**
of the same lane that crossed the line without disqualification. A timer
during the race, an isolated digit mask, or a reconstruction from a tape
does not establish that claim.

## Dependency audit

Baseline `3dfbfdd`, 2026-12-27 05:03 UTC. Read the arrows inside
[television and Screen](Broadcast.antt) as well as the outer arguments.
A certificate computed by the verified checker is distinct from a law
still required of the chip histories.

| Boundary | Evidence and remaining obligations |
| --- | --- |
| Cartridge | [screen](../src/scope.rt) checks the length, program, font, `Bound`, `Lift`, `Fastest 167`, stages, kernel and `Hardware`. Its inputs are the very same bytes in the machine bus, vector and glyphs. Identity of the dump against [the recorded digest](../PROOF.md) is external. |
| Start of clocks | [GatedClock](GatedClock.antt) takes adjacent switch and retention laws and alternating CLK0. [Cable](ClockRun.antt) connects the chip clocks. `Warm` takes reset pin and cell laws, WSYNC and held-cycle wiring. The frame still requires inactive RSYNC over the initial reference interval and normalized RES release. |
| Reset to vector | `ResetWires` supplies reset cycles and bus direction. [Networks and VectorLaws](../tools/reset-start.py) require the settled switch, precharge, retention and bus laws on the prefix, including cartridge responses. They give a reset PC and byte registers. The `First → ... Mask` result is a separate conditional branch. It does not imply the later CPU trace. |
| Processor and board | [Processor](Processor.antt) derives `CpuOutput`. The general entry point takes a live fetch and device relation. On the cold route [FetchWait](FetchWait.antt) derives the wait function, `Instruction` and device relation. [HeldFetch.core](HeldFetch.antt) derives `FetchCycle.Core` from its timing circuit. `Retain` and `Active` for one chosen data relation, and that relation at count 1,028, are still premises. The startup inputs include `EntryCells`, `IndexedCells`, `ZeroCells`, `LoopWires` and the [direction circuit](BranchPad.antt). [Coupling](Coupling.antt) derives `Transfer` from circuit, pad and retention laws. |
| Horizontal timing | [Sweep](Sweep.antt) excludes physical RSYNC after the second pulse by covering every intervening clock. [GatedClock](GatedClock.antt) supplies local resets, finite scan groups and both timing traces. The finite startup scans still require inactive RSYNC. |
| Device state | [Release](Release.antt) derives the cold device simulation. [SocketBus](SocketBus.antt) takes data pins for selected ROM and RAM reads with RDY high. Every other return value, including INTIM, can vary arbitrarily. [Continuous.timed](Continuous.antt) keeps the deterministic timer instance. |
| Frame and lane | A TOP and a later draw endpoint select the latest TOP and first subsequent endpoint. Each lane uses that TOP's RAM. `clean` and `over` are the qualification tests. A visible score alone cannot establish those tests. Need to relate any qualifying observation to its actual frame and lane. |
| Strip bus | [StripSelect](StripSelect.antt) derives both write pads and read directions including the WSYNC slots for the 151 instructions. It uses the same processor and board relations. |
| Player positions | [RasterCommands](RasterCommands.antt) supplies the position writes. [RasterEntry](RasterEntry.antt) recovers both comparator latches from the preceding HMOVE, so nodes 1774 and 66 are no longer inputs. `RasterEntry.Switches` still assumes switch, feedback and retention laws. [PlayerClear](PlayerClear.antt) builds both serializers' windows from configuration cells, storage and divider circuits. The four sampled histories follow. |
| Video | [PaintSupply](PaintSupply.antt), [MissileCells](MissileCells.antt) and [FieldColumns](FieldColumns.antt) derive `Paint`, field stores, missile retention and columns. [DigitCircuit](DigitCircuit.antt) and [BallCircuit](BallCircuit.antt) derive the digit gaps, output drivers, decoder and ball counter from switch paths. [BallSeed](BallSeed.antt) proves the nine initial levels of the ball from the same run. [BallEnable](BallEnable.antt) derives the ENABL cells and their history for the decimal point from five additional register switch paths. |
| Reception | [Bounds](Filter.antt) restricts gain and noise. [Transmitter](Transmitter.antt) supplies both sync signals to [Acquisition](Acquisition.antt) using the clear, 16 boundary slots and continuous sync circuitry. [Calibration](Calibration.antt) handles all cartridge palettes using [Carrier.Circuit](Carrier.antt), now obtained from the register switch rule. Only the older receiver needs `Active`. The switch equations and physical NTSC justification remain. |
| Result | Under these premises, both lanes have separate implications yielding `Recorded`, positive stop flag, glyph correspondence, timing, and `score z ≡ time a / 100` with `557 ≤ score z`. There is no end-to-end unconditional result yet. |

## Architecture trials

1. Use one inductive set for a monitor across **all frames**. This follows
   the program-invariant approach of [Moore's machine-code verification
   survey](https://www.cs.utexas.edu/~moore/publications/rs-verif-draft-5.pdf).
   Have the search propose states and have a separate checker establish
   closure, membership and safety. Reuse `step-sound` and `walk-in`.
   Strengthen the set when a new monitor needs address or opcode facts.
2. Factor the 6507 into control and datapath obligations, following
   [symbolic circuit simulation](https://www.cs.cmu.edu/~bryant/pubdir/tableaux99.pdf)
   and [pipeline refinement](https://www.cs.cmu.edu/~bryant/pubdir/CMU-CS-18-122.pdf).
   Reject a table of control bits indexed just by opcode, elapsed cycle
   and RDY. Across 38,764 sampled cycle pairs in 231 classes, 12 of the
   tested node/phase combinations varied inside a class. Node 644 differed
   at samples 705 and 771. Decimal mode also varies. A sufficient relation
   needs data and prior controls or a checked symbolic cone.
3. Start from board events and reconstruct the behavioral device state.
   A wrong initial phase already breaks the correspondence on the first
   WSYNC. For the 64-extra-clock capture, only phase 0 of 76 reproduced
   all 256 clearing stores with the initial hold clear. The other 75 first
   diverged at store 3. With hold set they failed at store 0 except at
   phase 0. These are falsification tests, not a proof of the inferred
   phase or a witness to all the television premises.

## Experiments and acceptance

* Baseline generation took 2.31 s. All 178 generated and copied source
  inputs matched the previous complete build by SHA-256. Native AnTT
  checks elaborated proof bodies with source-derived data declarations.
  Only stock Rattle checks the executable contracts and complete project.
* The first closed-set pilot needed two graphs of 36,761 and 91,413 states
  and a special path joining them. Direct absolute timer stores initially
  failed because absolute addresses were not handled by `store_ok`.
  The low byte suffices for both RSYNC aliases.
* A split on the decoded AND with a fitted immediate 1 at $F228 permits
  a single closed graph. The first version discarded precision on known
  inputs and refused the original in `screen`, even though `raster`
  accepted it. Keep the split only for an unknown A. The sentinel PC zero
  cannot be reached because each graph member must lie in $F000–$F7FD.
  Every read, both modifying writes and both JSR pushes are covered by
  the instruction proof. No successful sample sequence is needed.

### Unbounded RSYNC exclusion

* The new [raster check](../src/scope.rt) closes a 33,048-state graph
  starting at the successor of the second reset. The size is a diagnostic.
  [Quiet](../proofs/Quiet.antt) lifts the checked closure through arbitrary
  console replies. [RasterLock.no-reset](RasterLock.antt) excludes an
  RSYNC write at every modeled instruction from 273 onwards. This removes
  `SyncOutputs` from `television` for **all** CPU wire histories. It does
  not prove that the physical CPU follows the model.
* The stock build checked all targets in 796.2 s. The manifest of 179
  compiler inputs matched inside and outside the container. The resulting
  executable accepted `screen` on the original 2,048 bytes in 564.0 s
  with other jobs active. The word `proved` in that command refers to the
  cartridge obligations in [screen](../src/scope.rt). It says nothing
  about the remaining chip and receiver premises.
* With the same binary, `raster` accepted the original on both sides of
  five refusals. Change $224 to 3, $2C6 to 67, $229 to 3, $512 to 3 or
  $517 to 2, one at a time. Changing the AND proof to use remainder modulo
  3 also failed in `immediate-sound`.
* Hyperfine wall times, mean ± sample standard deviation. Identical native
  AnTT input with 8,966 declarations in 255 modules took 0.169 ± 0.009 s
  warm (8 runs) and 18.058 ± 0.626 s without cache (3 runs). Ten original
  `raster` queries per batch through Docker took 2.859 ± 0.616 s with
  the unproved candidate and 1.411 ± 0.096 s with the optimized checked
  executable (5 batches each). These are query times. Neither measurement
  includes verification of the Rattle contracts.

### All modeled TIA writes

* Add the A7 check to the same closure. [FinalWrite](../proofs/FinalWrite.antt)
  proves a property of an arbitrary bus monitor. It covers all opcodes,
  both writes in read-modify-write instructions and both stack writes in
  JSR. [WriteStream](WriteStream.antt) applies it to an arbitrary interval
  after instruction 272. A fresh interval log and the whole execution
  agree on the bus clock. A separate argument proves that each qualifying
  strip lies in this part of the execution.
* `Screen` supplies `StripWrites` from `CpuOutput` before accepting
  `StripReads`. There is no further demand for the value, address or
  time of a score write. Physical bus completeness and read direction
  during the normal and stalled cycles remain open.
* Seven negative controls failed in the expected declarations. They move
  the RAM or stack boundary by one, change the mask, change X after reset,
  select the wrong register, shift a pad sample, or alter write data.
  A fresh native check took 17.7 s, then both kernels checked 20,050 items
  in 2.7 s. The stock trial took 67.3 s. The stock build checked all
  targets in 412.8 s with 181 matching source inputs.
* For each of $0F8, $20E, $29B and $4AD change the zero-page operand to
  2, 3, 27 or 28. The RSYNC checker refused four of the 16 variants.
  The stronger checker refused all 16. Both accepted the original before
  and after the mutations. The stock executable also accepted the full
  `screen` check in 750.9 s while another build was running.

## Hourly review

**06:03 UTC**. The long feedback loop is the stock build plus running
the cartridge search under emulation. A native edit can be checked in
under a second with a warm cache. Check changes there first, then check
the whole graph and its executable separately. The closed graph removed
one family of obligations and proved the write monitor. Keep that
approach for program facts. The control table based only on opcode and
cycle still has counterexamples. The next major target is the *inverse*
bus relation. Every physical TIA write needs a matching modeled event.
It would let the RSYNC proof justify continuous scanning, exclude stray
writes between score stores and support the receiver's vertical sync
argument. Continue testing the actual switch equations through the two
startup resets. An exact timestamp on a logged instruction cannot by
itself rule out an extra write on a stall.

### Cold-start correspondence

* [StartupMatch](StartupMatch.antt) proves that for all 76 initial phases
  a zero release delay and the phase `(extra + 12) % 76` are necessary
  and sufficient for the 256 store timestamps to agree with the startup
  schedule. [Broadcast.from-cold](Broadcast.antt) obtains these conditions
  from the common clock, initial divider and clear latch. It proves
  correspondence for stores, retries and subsequent fetches without
  reading a trace. The reset vector and first six bytes are checked in
  [position](../src/position.rt). The next six bytes are projections of
  the physical loop path premises and should move into the ROM check.
* The new cold theorem invokes the general theorem on this same state.
  Its remaining output obligation starts at $F00C after 1,028 instructions,
  2,823 active CPU cycles and the two WSYNC delays. Phase is 21, A and X
  are zero and the hold bit is clear. The startup paths still contain
  opcode, direction, control and timing assumptions. The CPU divider
  holds on a synchronising pulse also need verification from power-on.
* A diagnostic compared all 2,934 cold cycles through the next fetch,
  including 256 writes and 110 retries. Shifting either way by one cycle
  produced 512 direction errors. An independent phase sweep checked
  19,456 scheduled stores. No joint witness for the entire theorem yet.
* Native AnTT accepted 9,059 declarations, then both kernels checked
  20,186 items. Changing the startup phase, exit phase, PC, store time,
  RDY at read release, fetch address, cycle count or instruction
  cut failed. The stock trial took 72.8 s and the full build 624.7 s,
  with all 182 compiler inputs matched. The original passed `screen` in
  469.1 s. Each single low-bit flip at offsets 0 through 5, $7FC and
  $7FD failed `position`. The unchanged input passed on either side.

### Continuous receiver

* [Acquisition.reading](Acquisition.antt) clocks one scalar stream from
  sample zero. It keeps the latest 3,648 samples. At the readout instant
  proved for either lane, every emitted number is that lane's qualified
  recorded time in hundredths and is at least 557. This conclusion needs
  no evidence of a correct decimal point. To prove emission for a visible
  picture, the separator circuitry is still required. Blanking gives
  `None`. Both results are conditional on the other inputs to `Screen`.
* `Horizontal` uses nine scans and local gate and retention equations.
  `Vertical` uses the last VSYNC write before release with D1 low, sync
  circuits and the two preceding and fourteen following CPU slots around
  the 593 monitored slots. These are explicit physical obligations.
  `Timing`, `Anchor` and `Visible` are no longer premises of `Screen`.
* The decoder can distinguish neighbouring readings at least 3,604
  samples apart. The tight example attains this. A separate schematic
  stream carries 557 and 554 readings 97 lines apart. Neither example
  establishes reachability by the cartridge. The proof still needs the
  transmitter to identify the finished lane.
* A fresh check of 9,172 declarations took 19.7 s. Both kernels checked
  20,456 items in 2.4 s. Eight controls failed, including changing lane,
  readout time, buffer length, blank result, number, sync edge, VSYNC
  data and glyph location. The original rechecked. Stock Rattle checked
  the project in 325.5 s, with 183 matching compiler inputs. Its executable
  was byte-identical to the one that passed the cold-start `screen` test.

### Shared retrace and VSYNC clearance

* The cartridge graph now follows the timer poll at $F285 and retains
  the accumulator through $F298. [VerticalFlow](VerticalFlow.antt)
  uses the fact that both cars start at distance zero to obtain an earlier
  drawing endpoint. The graph checks every exit from the retrace region
  and every entry into it. The last exit before the selected TOP is the
  zero store to VSYNC. Arbitrary responses and both lanes are covered.
* [VerticalSync](VerticalSync.antt) excludes **all** later VSYNC accesses
  that write through release plus 607 clocks, including buried writes,
  aliases and instructions straddling the endpoint. The clear is at
  least 231 clocks before release. [VerticalMargins](VerticalMargins.antt)
  supplies the histories at the two preceding and fourteen following
  clocks. The pin correspondence and retention of the VSYNC cell are
  separate obligations.
* Fresh native elaboration took 11.36 s for 9,224 declarations. Both
  kernels checked 20,576 items in 1.58 s. Eight proof mutations failed
  in the expected declarations. One earlier control moved the allowed
  exit to $F299, outside the region, so the implication still passed
  with an impossible exit. Moving the exit inside to $F296 failed.
  The original proof rechecked.
* Stock Rattle checked all 186 matched inputs in 227.45 s after a
  52.02 s trial. The original 2,048-byte image passed `screen` in
  378.08 s. Nine changes to the clear opcode, destination and ordinary
  writes aimed at the two aliases passed the previous `raster` and
  failed the new check. The original passed before and after.

### Continuous bus, counter and sync

* [Refine](Refine.antt) transports a single instruction, including
  provisional and duplicate accesses, across a relation that need only
  hold at addresses visited. The port consumes actual pin bytes. The
  new instruction law requires the address on release, R/W and RDY on
  retries and release, all write pads and preservation of a live fetch
  relation. The board law requires stall and read data agreement at each
  presented address and preservation of the device relation. These are
  substantive assumptions. Neither the fetch relation nor the device
  relation has been established on a full pair of chip histories.
* Both television entry points now derive output, read direction and
  uninterrupted scanning. The cold route uses the startup prefix up to
  and including the last untaken branch, then starts the two simulations
  at instruction count 1,028. Its extra branch hypotheses cover seven
  control transfers and the last six read paths. Neither route takes
  a list of matching writes, an anticollision condition on physical
  resets, a synchronized scan, or a receiver anchor.
* Physical tests covered 57,781,320 individual gate, charge and wire
  predicates in a late recording. The two sync latches had 1,086 and
  1,087 mismatches when advanced one sample. The horizontal equations
  also held across both startup pulses. A late recording starts on the
  opposite clock parity to the boot recording. Using the file index
  in place of the absolute sample number made every divider comparison
  fail. The last branch passed the path checks. Moving it back a full
  cycle caught a write and a wrong control condition. Moving it forward
  one cycle still passed. These checks cannot identify the branch or
  supply any universal premise.
* On the same 9,299-declaration input, hyperfine measured 148.2 ± 1.8 ms
  warm (6 runs) and 15.77 ± 0.32 s uncached (3 runs). A separate fresh
  elaboration took 16.79 s and both kernels checked 20,758 items in
  2.38 s. Fifteen altered proofs failed and the original rechecked.
  Stock Rattle took 62.80 s for the trial and 271.08 s for the build.
  All 192 compiler inputs matched. The executable was byte-identical
  to the one that passed the preceding full cartridge check.

### Cold device simulation

* [Quiet.resume](../proofs/Quiet.antt) carries a reached graph state
  and its reference RAM across a change of bus. [Untimed](Untimed.antt)
  runs the suffix with arbitrary delays and arbitrary non-memory data.
  The proof counts retries, advances by at least a fetch and covers every
  clock. After the last clearing group there is no physical RSYNC and
  the clock after every TIA write is a read. No horizontal or device
  timing premise is needed for this step.
* [Erase](Erase.antt) proves agreement with the RAM defined by the
  physical writes, including every alias. The CPU starts the suffix
  2,073 clocks after the horizontal origin. [Wsync](Wsync.antt) derives
  the four relevant node 406 levels, six latch updates and RDY.
  [Release](Release.antt) counts the retries to the actual release.
  At a phase-75 WSYNC the model sets hold while the physical latch
  clears. Allowing another write at phase zero would break agreement.
  The graph guarantees a read, which takes zero extra clocks.
* The cold proof now constructs the device simulation and picks the
  open peripheral inputs. There is no assumption about RIOT timer
  accuracy. The instruction law and initial fetch relation at the cut
  are still inputs. The remaining memory assumptions are the cartridge
  and RAM data pads at selected, ready reads.
* A private constructive test built unbounded clock, cable, coupling
  and WSYNC feedback histories with a single strobe at an arbitrary
  clock. Both kernels checked 21,063 items. Forcing a positive hold
  at every phase failed. This witnesses only that electrical interface.
  The boot and late captures agreed on 28,948 ready cartridge reads,
  3,627 RAM reads with known prior writes, 278,184 latch transitions
  and 227 wait lengths. The late window had 457 more RAM reads with
  unknown contents. Flipping the stored bit, shifting the ROM address
  or moving the phase broke agreement. Restoring them passed.
* Fresh native elaboration took 12.10 s for 9,382 declarations and
  both kernels checked 20,948 items in 1.82 s. All 17 changed proofs
  failed, including wrong RAM, hold, RDY, successor, transfer and cut
  laws. The original passed again. The stock trial took 61.99 s and
  the full build 221.73 s. The 197 inputs regenerated from the staged
  tree matched individually. The executable was byte-identical to
  the one checked on the original image.

### Review at 07:03 UTC

The graph and inverse bus argument now remove the global output and
device assumptions on the cold route. The slowest unresolved proof is
instruction refinement. An immediate register comparison at the fetch
boundary is suspect because of late writeback. Separate pending results
from committed registers. Test a switch evaluator with unknown nodes
against the pinned switch graph and actual sink and pullup rules. A
private pilot found a candidate pattern with definite control for 120
of 151 opcodes. It skips branches and indexed reads and has no checked
soundness result. Its scheduling also differs from synchronous rounds.
Use [symbolic trajectory evaluation](https://www.cs.cmu.edu/~bryant/pubdir/tcad99.pdf)
to test shared control and separate datapath obligations. Abandon this
route if a necessary definite node has a concrete counterexample.
In parallel, investigate palette alternatives at the receiver, player
position and continuous graphics storage. The scalar channel still
needs calibration and the full set of chip premises still lacks a
joint witness.

### Continuous player storage

Both television paths derive the four `Strip` proofs from one history.
`Glass.Image` exports the game's store sequence. [PlayerStrip](PlayerStrip.antt)
proves that each graphics update has a matching log entry, including
the case of an unrecorded retry at the start of a row. Repeated low
strobes preserve all four live and delayed bits of a column. The
initial bytes come directly from the physical buffers. Selectors,
VDEL, serializer drive and local electrical laws remain conditional.

* Independently enumerated the 128 devices incident on the 96 cell
  nodes in the pinned TIA data. The two recordings passed all 278,846
  adjacent transitions. Disabling copy missed 3,424 changes and
  inverting the input bus missed 38,880. These are falsification tests.
* Native AnTT checked 9,438 declarations in 12.30 s. Both kernels
  checked 21,084 items in 1.75 s. Eight mutations failed at feedback,
  timestamp, coverage, gap, buffer, width, player and WSYNC obligations.
  The restored source passed.
* Stock trial 34.03 s, build 287.84 s, 198 generated input files.
  The executable matched the previously checked screen binary.
  Input manifest SHA-256
  `e92331936ed05d3c3e8d8a5c4a88c0dfc6e78c0b59e63c24532fb8e8cf2f9e93`.

### Clock acquisition and reset

* The closed witness `GatedClock.correction` refutes unconditional
  slave retention on an active correcting edge. Neither television
  theorem requires `Before`, `Edges`, startup `Groups` or a separate
  `Deflection.Network`. Both use the same adjacent gated switch laws,
  including on the two startup RSYNCs. The later quiet interval is
  derived. The finite initial intervals are still inputs.
* Allowing arbitrary RSYNC activity, `Broadcast.power-on` proves the
  repeating PH0 high by sample 517 and loaded reset and read mode by
  sample 527 under held RES, switch laws and clock wiring. This bound
  alone does not put an arbitrary release in the required vector slot.
* Independently walked the pinned channels and checked the retention
  and divider equations on 139,422 colour transitions, including both
  reset writes. Checked the adjacent CPU cells through sample 602.
  Neither recording exercises the exceptional transition in the
  closed witness. Nine proof mutations failed, including unrestricted
  retention, early acquisition, shifted release and a wrong RSYNC cut.
* Clean native AnTT checked 9,549 declarations in 16.44 s. Both
  kernels accepted 21,401 items in 1.72 s. Stock trial 57.28 s,
  build 240.74 s. The screen binary was unchanged. The 200-file
  input manifest SHA-256 was
  `51f5a61343be4fd68472f2578b59520570030111a940b3eea964eadf8a85b6c0`.

### Palette over the entire run

* Both television entries now conclude [Choice](TopPalette.antt) for
  the same RAM pair as the finished car and the colour writes. Rebase
  two abstract RAM cells at each instruction outside the builder and
  use the checked successor relation for all exits. A qualifying car
  cannot be at the initial TOP. No limit on time since the finish.
* Trying to derive `Active` from the finish tests fails. In a timed
  instruction-level control with fixed colour switch and idle input
  after VSYNC 508, lane 0 kept distance $61, status $00 and BCD
  $05/$57/$78 while the pair changed to $00/$F7 at VSYNC 29,952 and
  $02/$F7 at 30,208. Attract mode requires different signal analysis.
  This control supplies no premise to the proof.
* Seven proof mutations failed. The previous `raster` accepted 36 ROM
  changes including 16 mirrored RAM stores. The new one rejected them
  all. Both accepted the original before and after. Hyperfine, one
  warmup and five runs of ten checks each, measured 1.126 ± 0.011 s
  before and 1.217 ± 0.015 s after, including container entry.
* Fresh native AnTT checked 9,578 declarations in 12.03 s. Both
  kernels checked 21,470 items in 1.88 s. Stock trial 28.50 s, build
  309.98 s, 201 files, input manifest SHA-256
  `8c629d78e16e04ec07f3d23fcef692345aa2f526d28cff5013ca1668ebae851d`.
  The same executable proved `screen` on the original in 411.61 s.

### Review at 08:03 UTC

* The CPU bottleneck is a simulation on legal pin sequences. A
  synthetic page-crossing indexed read on the pinned perfect6502
  changed from $1210 to $1310 while RDY was low. With one or two
  holds the resumed address differed from the provisional one.
  Without a hold the cycle sequence matched. Rebuilt the simulator
  and repeated the test. This defeats a blanket claim about stalls on
  any read. It supplies no cartridge counterexample.
* Focus the CPU proof on fetch stalls. Use the checked final-write
  invariant and the WSYNC latch to show that all other reads in the
  predicted schedule are ready. A forward argument must use only the
  prefix of pin responses, so it cannot appeal to absence of future
  RSYNCs derived from a completed CPU simulation. A proposed 195-node
  fetch abstraction still needs an inductive preservation proof.
* On the output side, recovering relative contrast within the line
  bypasses a false fixed-contrast invariant for parked cars. The next
  target is simultaneous player and colour register history from the
  graph and continuous cell feedback. Stock Rattle and the full ROM
  check remain the long loop. Exercise candidate monitors on the
  original cartridge early, separately from checking their proofs.

### Calibrated reception for all cartridge palettes

* Both television entries prove the four glyphs, blank or recorded
  result, and the same-lane lower bound through a causal receiver
  without a palette or contrast premise. Under the decimal point
  circuit laws a recorded result has a located emission. The reference
  is recovered from sync and a checked property of all eleven glyphs.
  The new circuit premise covers settled colour taps, DEL and closed
  luminance and blanking latches on the following half-cycle.
* Independently enumerated the 514 byte pairs and 113,358 possible
  pairs of ADC values with the previous mix allowed to range from
  52 to 168. Same-colour differences were at most 10, opposite ones
  at least 14. Thresholds 9 and 14 both fail. In 256 palettes ink
  is brighter than the background.
* Checked 49 nets and 108 additional devices on the pinned switch
  data. All 9,341,341 tests on 139,423 phase pairs passed. Using the
  earlier phase caused 76,651 misses. In a separate late recording,
  four of 506 sync windows had the marker and nonblank digits, with
  554, 554, 557 and 554 and no glyph bit errors. Moving the reference
  one sample lost every marker. These readings include live timers.
* Thirteen independent proof mutations failed. Fresh native AnTT
  checked 9,695 declarations in 15.16 s and both kernels checked
  21,665 items in 2.07 s. Stock trial 49.93 s, build 218.22 s.
  The original passed `screen` in about 394 s. The 204-file manifest
  SHA-256 was
  `f93528c94f586c0fd5451aa5b665974f9643dcf275ce43ea3b7e2d50818d1043`.

### Seven register histories from the bus

* Both television paths derive `Colour.Stores` and `PfStore.Stores`.
  One rule converts each asserted select, including those between
  nominal samples, to the corresponding CPU write. The relative
  instruction checks forbid later writes through the strip. This
  removes supplied selection histories and data stability. Local
  cell feedback, decoded port switch laws and board coupling remain.
* Independently checked incident channels of the colour, playfield
  and player configuration banks against the pinned data. For 42
  cells and 13 port selects, 285 distinct transistors, the decoded
  selects, writes, feedback and inverter outputs matched across
  278,846 recorded transitions. Reversing the write select caused
  4,241,237 mismatches. Substituting the preceding bus value was an
  ineffective negative control because data were already stable.
* Nine proof mutations failed including an alias, setup index, wrong
  port, late sample and an extension past the guaranteed interval.
  Fresh native AnTT checked 9,731 declarations in 16.49 s. Both
  kernels accepted 21,746 items in 2.32 s. Stock trial 37.04 s,
  build 314.49 s. The original passed `screen` in 520.40 s with a
  parallel proof build running. Manifest of the 210 inputs
  `4745f3f73892db77cf654168052bbb6d8ed0014cf81192e29a671743093fbf48`.

### Player configuration, motion and obstacles on the same bus

* Both TV paths derive the startup mirror intervals for all 61
  registers from 3 to 63. [PlayerPrefix](PlayerPrefix.antt) uses
  the checked loop bytes, the final-write theorem and coverage of
  every clock. The cold path covers the gaps through the final wrap.
  [StartupPad](StartupPad.antt) also derives two pre-loop read steps
  from the direction driver and latch feedback.
* The first graph guard failed on the original cartridge. The two
  $F2EB edges to $F004 are soft resets with X = $B9. They cannot
  select a TIA register in the clearing loop. Eight returns from
  $F569 reach $F17A after a detour which changes NUSIZ and skips the
  score. The corrected guard excludes $F177 through $F180, retains
  the loop at $F1FE, and checks every entry and protected write.
  A separate graph walk saw 33,100 states and 34,870 edges.
* Removed supplied size, orientation and serializer windows, the
  six position command histories, missile retention and playfield
  columns from `Screen`. The position circuit still needs local
  gates and the initial comparator states. A quiet interval cannot
  discharge those states if the count is parked at zero.
* Rechecked all 45 configuration, field, colour and enable/delay
  cells and 16 selects against 324 pinned devices. Across 278,846
  recorded transitions the local equations had zero misses.
  Inverting the write select caused 4,443,766 mismatches. This
  checks consistency of these laws on the sample only.
* All 15 proof mutations failed, including a lane swap, three
  motion offsets, two mirror indices and a column polarity change.
  The old raster check accepted all 20 modified register writes
  and the new one rejected all 20. Both position checks rejected
  six changed loop bytes. All genuine controls passed. Hyperfine
  on batches of ten raster checks, five runs after warmup, measured
  1.446 ± 0.041 s before and 1.660 ± 0.141 s after under build load.
* Fresh native AnTT checked 10,348 declarations in 18.10 s. Both
  kernels checked 23,020 items in 2.35 s. Stock trial 43.80 s,
  build 250.54 s. The byte-identical executable passed `screen`
  on the original in 453.95 s. The 222 staged and accepted inputs
  regenerated to the same manifest SHA-256
  `48bf6d1e2dbd064e6c593b998766e3fbddd79308b97437100505706fd867d17d`.

### Deriving stalls and CPU timing

* The cold theorem now constructs the wait function and the
  [processor instruction relation](Processor.antt). It no longer
  asks for either. [Refine.operand](Refine.antt) proves that every
  decoded operation reads PC+1, even if it discards the byte.
  [FetchCycle](FetchCycle.antt) recovers both cartridge bytes from
  the socket using just earlier bus accesses and the current RDY.
  The final-write guard and WSYNC propagate RDY up to the last
  access. Intermediate stack and read-modify-write stores have A7
  high. A whole instruction can therefore run after one ready fetch.
* Prove RSYNC quiet up to any finite horizon by consuming one held
  fetch or one accepted instruction. This works even for infinitely
  many holds. Only then use horizontal progress and the decreasing
  release delay to prove retries terminate. [FetchWait](FetchWait.antt)
  relates the two logs with a wait on the first read alone.
* Removed the final branch path and per-attempt read controls from
  the loop inputs. [ChipPad](ChipPad.antt) and [BranchPad](BranchPad.antt)
  derive direction, stall and the six final reads, including the
  untaken BNE, from continuous local switch and latch laws. The
  startup loop still needs retry buffers and held cell laws.
  Independently matched 233 nets and 429 devices to pinned channel
  data. All 216 clauses exercised, 9,882,156 enabled checks at
  46,365 transitions including 8,502 held, zero misses. Sampling
  the middle phase two ticks early caused 213,271 misses.
* The remaining CPU obligation is substantial. At instruction 1,028
  supply a live relation B. Prove that a held fetch asserts node 248
  and preserves B for the next clock. For an accepted fetch prove
  the clockwise addresses, directions and write data from valid
  prefixes, and B at the next boundary on a valid ordinary step.
  No model of the chip currently discharges this contract.
* All 21 proof mutations failed at their intended declarations and
  both clean controls passed. Fresh native AnTT checked 10,738
  declarations in 12.42 s. Both kernels accepted 23,587 items in
  2.002 s. Stock trial 37.91 s and build 231.56 s. Identical
  executable to the preceding original-cartridge run. The 227
  staged and checked inputs regenerated to the same manifest
  SHA-256 `ef34db2737c3d60f4d831d6662f2bb2c5b6939c3a9b0b2aa7b9fd5f1afc7b473`.

### Review at 09:03 UTC

* Fetch-only retries survived the timing proof. The slowest
  unresolved step is now choosing a small inductive CPU relation.
  Compare a cut just after opcode fetch, when delayed register writes
  have landed, with the proposed 195-node prefetch cut. Test
  preservation with unknown past charges and arbitrary inputs before
  generating proofs. A correlation on recorded runs cannot justify
  forgetting a node.
* For positions use the earlier cartridge HMOVE and consequent
  circuit recovery to remove the two comparator initial conditions.
  For video use the gap in each player's serial output to rule out
  its contribution to the other player's pixels. Keep new monitor
  checks in small native trials before the full stock acceptance.

### All startup read directions from one circuit

* [LoopControl](LoopControl.antt) follows the two delayed write
  causes and the instruction latch across the indexed store, any
  number of retries, TXS, INX and BNE. The same argument gives the
  first six reads of both branch cases. The taken case adds the next
  four. The live induction in [Broadcast](Broadcast.antt) supplies
  the accepted opcodes and RDY from the earlier execution.
* On the cold route removed the entry and following indexed-store
  direction, driver and read-decode bundles and the per-gap
  `QuietPaths`. The new `StoreContacts` still needs the chip edge
  from 75 to 76 and ordinary-store TIA wiring. Startup address,
  register, timing, held-cell and bus laws remain.
* Independent cold checks found 11 entry reads, 256 stores, 366
  attempts including 110 holds, 1,536 reads in the common six and
  2,550 in the ten-slot taken gaps. The two read counts overlap.
  Extending each gap by one failed 255 times, skipping the initial
  retries failed twice, and assuming another indexed store failed on
  the wrap. Ten proof mutations failed at the intended declarations.
* Fresh native AnTT checked 10,795 declarations in 12.77 s and both
  kernels checked 23,707 items in 1.97 s. Stock trial 57.13 s, build
  279.42 s with the cartridge check running concurrently. Same
  executable as the previous CPU milestone. Regenerated and checked
  manifests agree on 228 files, SHA-256
  `8448365c5011d9c29a5cf7d9437778d4b940d813e218efae4d0f3dd14ad8a101`.

### Player and ball circuits on the strip

* `Screen` drops the two comparator seeds, `Digits`, `Output`,
  `Pixel`, `Dot`, `Between`, `Raster`, `Channels`, `Store` and
  `Decoder`. New inputs are the local switch, feedback and retention
  laws `Mixer` and `BallWires`, the revised `PositionCircuit` and
  `BallSeed` at each strip origin. The ENABL cells `FirstBall` and
  `StoredBall` and the history `Carry` remain for the decimal point.
* `BallSeed` is not a constant of the run. A recorded soft reset
  passes through another ball launch and disturbs it for one line.
  A power-on argument alone cannot supply it. Search back for the
  last launch before each strip instead.
* The startup HMOVE through mirror $6A overlaps HMCLR. Two feedback
  equations fail there, and their domains exclude it.
* New checks refuse RESBL writes at $0525 (operands 20 and 84) that
  the preceding checker accepted.
* The next candidate also derived `Carry` and the ENABL cells and
  passed the stock build, but its executable **refused the original
  cartridge**. The guard forbids any ENABL write on the suffix from
  $F1BF, and that check also walks later rows through the store at
  $F1FA. The theorem then says nothing about Dragster. It is not in
  this tree. A passing build must be followed by `screen` on the
  original bytes before a milestone counts.

### Held fetches at any instruction

* [HeldFetch.core](HeldFetch.antt) reduces `FetchCycle.Core` to two
  duties. `Retain` preserves the chosen data relation on a frozen
  fetch. `Active` runs one ready instruction and returns to SYNC.
  Node 248, the read direction, the opcode and the return to a clean
  fetch follow from an invariant on the timing latches, for all
  opcodes and arbitrary RDY, including stalls inside an instruction.
* `cold-television` now uses it. In place of the whole `Core` it takes
  the switch laws `HeldFetch.Circuit`, the two duties for one data
  relation, and that relation at instruction 1,028. `Tracks`, the
  first clean return (cycle 9) and SYNC at instruction 1,028 are
  derived on the cold CPU history.
* `Inputs` in that circuit assumes the RES, IRQ and NMI pins stay
  released on the running CPU. All other clauses are local switch laws.
  Every clause held on 11,994 settled windows of random stalled
  programs, and its tables match the pinned channel data.
* Three mutations of the connection failed at their intended places.
  Native AnTT checked 11,100 declarations in 16.58 s. The stock build
  took 561.56 s and its executable, unchanged at SHA-256
  `745580c2fe52bf2ad80d8dfe0d7d658edb48554c3c9133b0a081997d7b347854`,
  proved `screen` on the original in 546 s. The 243 inputs have
  manifest SHA-256 `66ef20aa433a7ad14f3e510b4fbb0ef4fbdb3366d208405cd763af0d963509f3`.
* Five proof mutations failed in `HeldFetch` and the clean version
  passed.
* Fresh native AnTT checked 11,100 declarations in 13.26 s on this
  tree. The stock build in an empty directory took 314.05 s with the
  cartridge check running. That executable proved `screen` on the
  original in 427.93 s.
  The 243 staged and accepted inputs regenerated to the same manifest
  SHA-256 `62344511855d2b28fc940034216d304886a4a49f0d23d4a9ff4b95572f0f66a8`.

### ENABL cells from the cartridge and one cell law

* `Screen` drops `Carry`, `FirstBall` and `StoredBall`. The decimal
  point conclusions no longer take them or `Recorded` as hypotheses.
  [BallEnable](BallEnable.antt) derives all three from the checked
  cartridge graph and the new local law `BallCell`, which is
  [BallStorage.Circuit](BallStorage.antt): the ENABL select decode at
  node 682 and the cell 2574 / 1683 / 2078 with its hold gate 91, at
  every sample. `BallSeed` at each strip origin is still a premise.
* The parked candidate refused the cartridge because its suffix guard
  forbade ENABL on the walk from $F1BF, which also covers rows 6
  through 0 and their store at $F1FA. The guard now forbids $F200 on
  that walk instead. The graph monitor adds `row_edges`: an edge from
  the score loop to $F1DC needs a known Y below 7. `Install.Ordered`
  records Y = 7 at each row entry. [BallPath.entering](BallPath.antt)
  then shows no ENABL access between the setup and the entry of the
  top row, and [BallHistory](BallHistory.antt) uses it for the first
  row only. Later rows may store at $F1FA.
* The checked branch leaves the numerical report independent of
  `BallCell`. Only the shape and decimal display conclusions need it.
  The calibrated decoder supplies a blank or a visible result. The
  latter includes the lane qualification, value and lower bound.
* The incident channels on 2574 are the write gate from 361 and
  feedback from 2078. There are eight pull-downs on 682, one on 91,
  one on 1683 and two incident channels on 2078. Independent reduction
  on the pinned TIA agreed on 30,654 boot transitions and 248,192 race
  transitions. Substituting node 360 for 361 failed on 48 race samples.
  These are diagnostics. The cell equations are still a premise.
* The native checker rejected eight mutations at their intended
  declarations. These changed the row threshold, row edge, clear guard,
  entry Y, data pin, write offset, saved interval and ENABL selection.
  The stock executable accepted the original with `raster` on both sides
  of six refusals at offsets $184 (two mirrors), $15B, $1DB, $1FB and $208.
* The clean stock build passed all six targets in 428 s. The original
  2,048-byte cartridge returned `screen: proved` in 505 s. The 248
  generated and source inputs matched the stock workspace, manifest
  SHA-256 `6b643b206ccad4056ab581f6c8560f4bc1397747464bfe0aad6b73a17fe9aaf9`.
  Executable SHA-256 `8a7d6f147a089479b7a97d14de0f6a53b8ba01585642c7012b9f6f2bb6c316d6`.

### Deriving the contacts for every clear-loop store

* `board-edge` derives each TIA latch transition after sample 3 from
  the board clock, cable, decoder, pad retention and RDY feedback.
  `store-window` takes the address bit on writes and RDY at the actual
  pin sample. Every intervening latch step is still required and proved.
  `store-contacts` transports these facts to all 256 iterations.
* The return window obtains its five clear equations from `Stable`.
  The remaining `ReturnTiming` premise is weaker than `ReturnScan`.
  The reset generator also reconstructs the repeated 357–728 contact
  from its first occurrence. Neither earns an extra family.
* Six mutations broke the expected proof step, covering the pin,
  address, latch edge, retry phase, decoder and retention indices.
  Restoring the source passed. A fresh stock build took 433 s and
  the original cartridge gave `screen: proved` in 514 s. Manifest
  SHA-256 `c05f7e6b8119624e5ba1a3af44f07105fea527fafecad82cd6cf620ff71ade57`
  covers the 248 source and generated files. The executable hash
  was unchanged from the ENABL check.

* Both startup waits now get the latch transitions and clear gates
  from the board. RDY is used only at the sampled pin in each six,
  while the TIA still steps through all six. The adjacent high-clock
  samples of 1899 agree by the horizontal clock and decoder proof.
  The two timing inputs retain `Idle` and the sense of 406 on the low
  samples of the clear and, for phase one, the final high sample.
  No net family removed here. Mutations to the clock pair, ready index,
  preceding edge, two clear phases and board edge all failed in their
  respective derivations. The restored proof checked. A separate stock
  build took 408 s and the original cartridge passed `screen` in 454 s.
  The 248 generated and source inputs matched manifest SHA-256
  `1b79e0cdf84852eb80d4c324f0ea6101898f61eca80b30a58dbc437e6a563908`.

### Colour, playfield and missile registers

* [The register generator](../tools/registers.py) finds each feedback
  contact, the bus pass device, inverter pair, hold gate and decoder
  at the pinned TIA outputs. The one switch rule ranges over the 120
  observed nodes of 34 cells. Colour, missile and playfield storage
  follow from discharge paths on these channels. The preceding inverter
  controls the feedback discharge. No stored data bit or address pulse
  is an input. This removes the storage equation on the first transition.
* A separate native comparison proved the previous three contracts imply
  the new rule on every wire history, including sample zero. The reverse
  comparison module checked 127 declarations. The in-tree proofs now
  need only transfers after sample one. ENABL is still separate so the
  numeral result does not depend on the decimal point.
* All 104 matching switch patterns passed a diagnostic on 420,654 boot
  and 248,192 late transitions. Every selected bank saw a write. Eleven
  mutations of inputs, gate, phase, scope or clock failed and the clean
  form checked again. Stock Rattle passed all six targets in 363 s.
  The original cartridge returned `screen: proved` in 465 s. All 249
  inputs matched the regenerated manifest SHA-256
  `fb2ce8ff14fe38f00bc2f381d84182e593dce76b8def6c20f1b6ab4609d00722`.

### Second WSYNC wait

* The clearing loop now carries the earlier addresses and read directions
  in `Trail`. Each retry uses only the preceding prefix of the tenth line.
  Pin 773 on the last retry is a read, so the WSYNC decoder is quiet
  throughout release. This supplies all 68 retries and removes
  `ReturnTiming`. The first wait can release during a write.
* Ten mutations to the prefix, pins, phase, count, locations and release
  proof failed at their intended checks. The restored native proof passed.
  All six stock targets passed in 354 s. The original cartridge returned
  `screen: proved` in 467 s. All 249 regenerated and source inputs matched
  SHA-256 `191eb526f446fa9c5cbd1e0fdf6b4eda53eef2ce22af257f3506d43ba5fdb24c`.

### Playfield column circuit

* The register rule now follows the two passes into 549 and 662.
  A floating terminal without a pull keeps its preceding charge. The
  eight multiplexer outputs use the same discharge rule as the register
  banks. The proof uses neither the initial mux sample nor the first
  transfer. A separate 138-declaration native check proved the previous
  three storage contracts and column circuit imply this switch rule.
* All ten outputs agreed across 420,654 boot and 248,192 race transitions.
  Driving either pass with its previous gate gave 89 boot and 1,064 race
  mismatches. Nine proof mutations failed at the intended declarations.
  After restoration, all six stock targets passed in 361 s and the real
  cartridge returned `screen: proved` in 435 s. All 249 proof inputs
  matched the regenerated manifest SHA-256
  `071aa4f36237d4b3a40730b187d28f195d293352d594b71cc5e1c19054ed62b6`.

### Display mixer and width controls

* The same switch rule now covers 272 probes. The proof follows the
  two discharges in each cross-coupled pair, using the preceding level
  on the first pass. Only the seven master loops need the existing
  active and unblanked guard. The seven slave and four light loops
  hold independently of it. Initial combinational mixer outputs and an
  unused control at 1189 are unnecessary. A separate native implication
  check derived the new rule from the former circuit and storage inputs.
* The 125 gate checks passed on 668,846 boot and race transitions.
  Removing the activation guard gave seven failures, six at 1122 and
  one at 239. Twelve proof mutations failed. Stock Rattle passed in
  345 s and the original cartridge returned `screen: proved` in 474 s.
  The 249 regenerated inputs matched SHA-256
  `0b099d0bf6ff3cc678042bd656a2a2988c3b1198996faa1ba706f7b97f095062`.

### Initial horizontal reset interval

* The proof now carries the address bit on both dummy reads through
  the entry and derives the pins for cycles 1 through 34. Only the
  first two stores are used. No result about the first WSYNC stall
  is needed. The quiet interval covers every initial phase and every
  full line before the first wait, with no upper bound on reset delay.
* `ColdStart` extends the inactive RSYNC prefix by one sample, through
  `start-index + 12`. The old premises imply this extra sample for
  every history by `cold-start`, using the first full line when one
  exists and the first partial line otherwise. It remains an input.
* Eleven mutations failed, including omitted reads, shifted pins,
  longer intervals and errors in the reverse implication. Stock Rattle
  passed in 399 s and the real cartridge returned `screen: proved` in
  443 s. All 249 regenerated inputs matched SHA-256
  `ffa0766ba6d3bf6ea5d8059343b4d644bba4efbd21505dc8e807b87e0515c61c`.

### First WSYNC wait

* `first-stops` inducts only on the number of previous unsuccessful
  retries. Their read pins extend the RSYNC-free prefix through the
  next sample. Even when node 406 masks the write at offset 77, the
  address is still live at 79. A clear at the release sample overrides
  intervening strobes. Phase zero uses that clear directly.
* The first wait needs no new node-406 law or restriction on the reset
  delay. `WaitTiming` is now an intermediate result. The proof uses the
  same physical board and latch inputs for the first and second waits.
* All 13 mutations failed, including early and late reads, the clock
  polarity, address retention, release and wrap. Stock Rattle passed in
  334 s and the original cartridge returned `screen: proved` in 444 s.
  The 249 regenerated inputs matched SHA-256
  `acaeb1ed2abcc0ddac41cd0ffb236e2adb39e6ab6683b21bc63f9a0419e500e0`.

### Ball reset, divider and relays

* The switch lookup now includes 337 terminals. This adds the local
  reset and motion paths, a driver pair, the gated divider and both
  banks of the serial counter. A native check of the converse derives
  every entry from the previous 272-terminal rule and `BallWires`. The pad switch rule derives `Gates` and `Video`.
  The phase seed and the decimal-point enable remain separate.
* Across boot and race the 50 discharge equations, one positive rail,
  15 pass contacts and five guarded feedback paths agreed. Forcing
  feedback without the divider guard gave 22 failures on the short
  boot capture. Thirteen proof mutations failed, including changes
  to the clock, rail, endpoints and feedback path. Stock Rattle passed
  in 319 s. The original cartridge returned `screen: proved` in 443 s.
  The 249 regenerated inputs matched SHA-256
  `1a80081ac42044c1e6ab5bd55383c28226ab9d2bed1d363bcf61dab1afd11710`.

### Input pads and sync circuits

* The topology in `tools/ports.py` follows incident transistors to a
  rail, data bus or storage terminal. It checks the drivers on both
  rails and uses previous inverter levels while the input is closed.
  The longest path to ground has four devices. The 141 outputs give
  both the pad circuit and the horizontal and vertical sync circuits.
  An uncached native implication check also recovered the lookup from
  the former two inputs.
* There were no differences on 59,312,341 boot and 34,995,199 race
  observations. Delaying the storage gates produced 9,240 and 5,440
  differences respectively. Fifteen proof mutations failed. Removing
  the phase mask at 2509 was equivalent because 801 is inactive during
  that phase and was excluded from the fifteen. Stock Rattle passed
  in 331 s. The original cartridge returned `screen: proved` in 439 s.
  The 250 regenerated inputs matched SHA-256
  `de9e15486542bd96a2a638f1b7740ea638a345fffd6d4f55ca45a0811ad46480`.

### Ready feedback and board contacts

* The feedback path from 1482 through 1907 to 1482 follows from the
  pad switches from sample four onward. Earlier samples are unchanged.
  The physical harness has twenty contacts. The CPU samples RDY on
  the same row. The TIA receives the selected data on the following
  row. A12 is immaterial where A7 already masks the write.
* The previous board and ready assumptions suffice for the new ones
  in a separate native implication check. All 16 proof mutations failed.
  Sampling RDY on the same row agreed on all 668,848 rows. Delaying
  RDY one row gave 446 differences on the race trace alone.
  Stock Rattle passed in 363 s. The original cartridge returned
  `screen: proved` in 470 s. The 250 regenerated inputs matched SHA-256
  `5632db9f803e9d88898838a36498adabf4b211382b7c395cf23c88922f8bba73`.

### Reset contacts

* One timeline now spans reset and release for every extra hold
  length, including zero. Only six of the sixty stable clauses at
  sample 15 are needed. The cable supplies both clocks throughout.
  The proof discards two RDY contacts per extra hold cycle and
  derives the first two direction transitions from reset and inhibition.
  Seven direction transitions are still sampled.
* A separate uncached implication check recovered the new input
  from the previous assumptions, for arbitrary extra hold length.
  All 15 proof mutations failed. Stock Rattle passed in 336 s.
  The original cartridge returned `screen: proved` in 473 s.
  The 250 regenerated inputs matched SHA-256
  `437853e43041737e4b909bfe3f3f609014cf7f1bb52756d899ba9bb3a4c51caa`.

### Both player circuits

* The register switch rule now covers 643 outputs. The additional 306
  cover the two stages of the graphics registers, their configuration,
  spacing and serialization. Complementary address rails 30 and 1917
  exclude writing and copying together. A separate uncached implication
  check recovered the revised rule from the old rule, pads and players.
  All 18 proof mutations failed and the original passed again.
* Starting the rule at raw power-on would be wrong. At sample 8,
  nodes 695 and 1641 disagree with the delayed values required even
  by the old player circuit. The rule starts at the beam origin.
  A single history starting at raw sample 654 passed 39,702,155,583
  register checks through sample 61,745,841. This tests consistency
  on that interval only.
* Stock Rattle passed in 360 s. The original cartridge returned
  `screen: proved` in 430 s. The 250 regenerated inputs matched SHA-256
  `4e8b8ae863a6770a8afb566d0391bcdbdcb6c6ef7360b5c23540f42e9b2cc77e`.

### Positioning both players

* The same switch rule applies to 868 distinct TIA outputs. Six divider
  outputs have both a static equation and a feedback observation after
  reset. The latter uses the old level only when its clock sources
  allow it. The request, comparators and rows use the original intervals.
  The rule does not assume a position, write time or entering state.
* In a separate uncached check, the old register rule and position
  circuit imply the new rule for every beam, epoch, first line and
  line count. The forward check included both decoder branches.
  All 22 mutations failed. On one history, 53,594,822,730 checks of the
  868 outputs passed. The six static equations were also tested in the
  earlier run. This cannot establish the rule for arbitrary histories.
* Stock Rattle passed in 261 s. The original cartridge returned
  `screen: proved` in 476 s. The 250 regenerated inputs matched SHA-256
  `ad9f2056bbd1c9b19df1b4c78d767a568b7b274a9bf7caf70466044ff25253d8`.

### Ball state from the last launch

* [BallSeed](BallSeed.antt) derives all nine levels at the strip
  release for the selected lane. The cartridge checker follows the
  initial launch and proves that subsequent paths preserve the launch
  conditions. [BallPass](BallPass.antt) locates the last one. The two
  releases have phase 53 and lie 76 clocks apart. HMBL, RESBL and HMOVE
  come from that run. The extra early read interval follows from reset.
* A single scan does not suffice. The counter can miss the comparison
  if it starts at the wrong value. [BallPrior](BallPrior.antt) supplies
  the preceding quiet interval, including the scan across instruction
  1,028. [BallAny](BallAny.antt) covers all 16 motion values.
  [BallScans](BallScans.antt) carries the result to the selected strip.
* The register rule now covers 887 distinct outputs. The extra 19
  expose switch and storage behavior, with no initial divider value
  supplied. One history passed 54,767,981,314 register checks. All 26
  mutations were rejected and the restored proof passed.
* Stock Rattle passed in 288 s. The original cartridge returned
  `screen: proved` in 508 s. The 271 regenerated inputs matched SHA-256
  `86a2e5cedd5dfa2acc26ab71cad3dbcd505759efbd47313f27ab11421aca8af9`.

### Colour and decimal point

* [RegisterNet generator](../tools/registers.py) derives the ENABL
  select, inverter, write and feedback paths from the channel list and
  applies the same switch rule to the colour network. DEL at node 37
  uses the external board pull. Ground wins on the ratioed delay taps.
  The board pull, sampled levels and delay rule still need physical
  justification. The rule now covers 942 distinct outputs.
* [Screen](Broadcast.antt) uses the extra probes for the decimal point
  only when requested, and for calibration only on the calibrated
  branch. A separate uncached implication check recovered the previous
  `Screen` from the new one. Both lanes, stopped status, visible digits
  and the bound are unchanged. All 14 mutations were rejected.
* On one history, 58,163,966,600 register checks passed. An independent
  ENABL test covered 9,146 writes and 2,033 inverter changes. The colour
  audit covered 147 devices and 124 paths. These are consistency tests.
* Stock Rattle passed in 288 s. The original cartridge returned
  `screen: proved` in 584 s. The 271 regenerated inputs matched SHA-256
  `0337bd3d69edb0db61def3646ef12df25c7118ee91d7aeb0a21a40152bb62415`.

### Index retention and zero-page addressing

* [CpuConduction](CpuConduction.antt) uses every incident channel at
  each node. A path to ground wins. With no path to ground, a path to a
  pull or supply gives a high. Otherwise a floating component retains
  a unanimous previous charge only when all its members store charge.
  Separate conditional retention rules cover selected latches. The
  [generator](../tools/cpu-cells.py) normalizes 3,510 devices to 3,220
  channels. This instance has 61 storage nodes and 366 retention rules.
* `CpuCircuit` covers the 37 consecutive pairs from running sample 38
  through sample 75, relative to each cold start. [CpuBoundary](CpuBoundary.antt)
  gets the enables from the earlier accepted fetches and projected
  clock. The operand comes from the read at offset 7. Its address
  and the store path still use `IndexedCells`. The checker derives
  720 requested values and their dependencies in 2,672 terms.
* A separate channel census and trace comparison checked all terms.
  On one boot and race, 61,745,841 pairs passed, with 602,088 distinct
  pairs and two unused retention rules. The arbitrary-stall and other
  test programs covered 247,986 adjacent pairs including 307 touching
  the simulator iteration cap. Settled-window checks found no failure.
  Some unresolved oscillations violate the candidate continuation of
  this law beyond the required window. They remain open. No controller,
  initial charge or stall was excluded from the theorem on this basis.
* All 15 negative checks failed and the restored proof passed.
  Stock Rattle passed in 287 s. The original cartridge returned
  `screen: proved` in 559 s. All 277 regenerated inputs matched SHA-256
  `af3aa0286283cfb1acd48aa7c754199daac8d100912a42659f4c78c517214c60`.

### Indexed fetch and first store

* [CpuCursor](../tools/cpu_cursor.py) proves the 16 program counter
  stages, increment, transfer and buffer controls from the prior counter
  and the chip rule. The address at sample 63 is 0x1007 before the
  cartridge response is used. [CpuStore](../tools/cpu_store.py) proves
  the store path and its data drivers. [CpuStoreClock](CpuStoreClock.antt)
  gets their phases from the same clock. The 37 transitions now use 98
  charge stores and 534 conditional retention rules.
* An independent netlist and trace check matched all 3,220 normalized
  channels and 5,372 generated levels. The 61,745,841 boot and race
  transitions exercised all but eight retention rules. Another 76
  traces covered 2,724,772 pairs, with all five negative controls
  detected. The separate audit on settled samples passed, including
  m0. Counting oscillating samples as settled gives three failing
  clauses on m0 and four in the base audit. The physical model for
  those cases is still open.
* All 22 negative proof checks failed and the restored proof passed.
  Stock Rattle passed in 408 s and the original cartridge returned
  `screen: proved` in 586 s. All 280 regenerated inputs matched SHA-256
  `0a1c3a9bc700c7cdc5809f5e06051218bc7e5478e926c41ca7d4f3c0c304a16a`.

### First instruction fetch

* [CpuFirstClock](CpuFirstClock.antt) obtains alternating phases,
  the vector bytes and the bits at reset stage T5. The chip rule now
  applies from vector sample 5 through sample 84, or 79 consecutive
  transitions. It includes 106 storage nodes and 570 retention rules.
  [CpuFirst](../tools/cpu_first.py) derives the 47 access signals and
  the address and load circuits. It uses the socket after proving the
  read direction. The old `First` bundled two extra low-phase RESET
  values at vector samples 8 and 14. They are unnecessary with 943 off.
  This proof does not claim those two pad values.
* Independent checks matched 730 cable samples, 85 vector phases and
  926 generated terms. The long boot and race left 12 retention rules
  unexercised. The same 76 traces and settled-window audit passed,
  with the same unresolved oscillating windows as above.
* All 12 negative checks failed and the restored proof passed.
  Stock Rattle passed in 458 s and the original cartridge returned
  `screen: proved` in 637 s. All 282 regenerated inputs matched SHA-256
  `d59f44613b4390484ef35a63a14295110b8320f95f825e63b1f3535661a26bf5`.

### Entry to the clearing loop

* [CpuEntry](../tools/cpu_entry.py) derives nine accepted reads in
  order, including both dummy reads. Each one proves the address, read
  direction and RDY before taking the cartridge response. RDY at the
  next read follows from the previous read and the board clock. At
  running sample 53 the accumulator and X are zero and the PC is 0xF006.
  `switched-entry` relates this to the fourth abstract step. The chip
  interval is unchanged, with 111 storage nodes and 684 retention rules.
* An independent check matched all 10,742 emitted entry levels, 981
  first-fetch levels, the nine offsets, and the register state at
  entry. The 61,745,841 transitions of one boot and race missed 13
  retention rules. The 76 additional traces and settled-window checks
  passed. The iteration-cap cases remain open as above.
* All 42 negative checks failed and the restored proof passed.
  Stock Rattle passed in 551 s and the original cartridge returned
  `screen: proved` in 593 s. All 283 regenerated inputs matched SHA-256
  `02f52f77bed10404266ed0b1ce198781a1ac717f94c1cbecd12b36898520cf87`.

### Reset vector

* The switch law spans 85 transitions at the socket, from sample 2
  through the transition ending at 87. It has 120 storage sites and
  684 retention clauses. [CpuVector](../tools/cpu_vector.py) derives
  the two reads at 0x1FFC and 0x1FFD. The 53 preliminary direction
  terms precede the board response. All 1,229 terms used for the
  addresses are independent of the data pads. The two cartridge
  offsets are 0x7FC and 0x7FD. [CpuVectorClock](CpuVectorClock.antt)
  proves the two reads leave RAM unchanged and shifts every later
  response to the running CPU.
* The independent check agreed on 2,542 emitted vector signals and
  53 preliminary results. The boot and race covered 61,745,841
  transitions and missed 13 retention clauses. The 76 further traces
  and all settled audit samples passed. Including oscillating cases
  gives the same three m0 and four base audit failures.
* All 15 proof mutations failed and the restored proof passed.
  Stock Rattle passed in 492 s and the original cartridge returned
  `screen: proved` in 579 s. All 286 regenerated inputs matched SHA-256
  `c8e5d7d474639d6f5e63607696a99f001c404e3a3b7dedd4b04aa3dbdcbe24ce`.

### Reset network

* [CpuReset](../tools/cpu_reset.py) derives all 1,831 components
  of the original `Networks` record, including 11 response steps
  in order. Each uses the previous quiet board state and the derived
  direction before using RDY. The 15 remaining external high samples
  are projections of the original record. The chip rule now covers
  steps 2 through 140 at the reset clock origin, with 124 storage
  sites and 692 retention clauses. Net families removed here are zero.
* Independent checks matched 4,059 emitted and 43,651 inferred
  levels, including the release and all 11 RDY intervals. The long
  trace missed 13 retention clauses. The 76 further traces and
  all settled audit samples passed. The oscillating cases remain.
* All 14 proof mutations failed and the restored proof passed.
  Stock Rattle passed in 487 s and the original cartridge returned
  `screen: proved` in 655 s. All 287 regenerated inputs matched SHA-256
  `c41ee17d4bef901711378395561f470832b42754138d6d4ed8705665292f39bc`.

### Reset holds and arbitrary stalls

* [CpuHold](CpuHold.antt) derives direction and internal reset levels
  from the same circuit at each transition starting with the acquired
  window, through step `6 * (extra + 2) + 140` inclusive. It uses
  the external low RES level on samples 1 through `32 + 6 * extra`.
  This adds storage on 1036, connected only to 67 through gate 943.
  There are now 125 storage sites and 692 retention clauses. The
  extension in time and that storage site require justification too.
  The later store-clock argument uses only three edges.
* Two settled histories falsify unconditional 1373 retention during
  stalls. The first failing pairs in `s9375016_m4` and `s9375017_m4`
  were 19424–19425 and 18578–18579. [BranchPad](BranchPad.antt)
  now needs it only when 248 is low or 862 is high. Fetch and retry
  use separate timing arguments. [ScanSpan](ScanSpan.antt) derives
  progress inside a valid action. The last TXS establishes the next
  timing seed. The hypotheses still include the two held CPU laws
  and their starting relation. There is no new bound on a wait.
* The pinned netlist has 3,220 channels. At extra 65 all 422 low pin
  samples matched. The 76 traces covered 2,724,772 pairs. On the long
  history 13 clauses never fired. The settled audit passed, including
  m0. Counting oscillating samples gives three failures on m0 and four
  on the base audit. The model still needs a settling argument.
* Two sets of 15 proof mutations failed. Both restorations passed.
  Net families removed here are zero.
  Stock Rattle passed in 549 s and the original cartridge returned
  `screen: proved` in 501 s. All 290 regenerated inputs matched SHA-256
  `3e70140768899a77b5c73ef1b8a8d5ec908d87c3efaad97284bbe4d2438efcea`.

### Reset contacts

* [ResetBoard](ResetBoard.antt) projects the same pad and harness
  laws to both reset and active operation. [Broadcast](Broadcast.antt)
  uses the actual clock transitions to derive discharge, read direction
  and RDY at the last high sample. This moves the board origin earlier
  by `extra + 11` clocks. It leaves the clock acquisition hypothesis open.
  There is no level requirement on the preceding RDY sample. At raw
  offset 2 the proof uses the contacts on 958, 1449, 944 and 197
  directly. Offset 3 takes the first reply.
* Independently decoded 141 pad contacts, 257 paths and 20 harness
  wires. On the cold trace samples 198 to 653 covered 64,282 active
  contact checks and 152 wire checks. Only two of the twenty wires
  were active there. All were active in the next 534 samples. The CPU
  table and the frame, first read and release conclusions were unchanged.
  Nine bit flips and 16 proof mutations failed, and restorations passed.
* The high and low RES conditions are still counted separately.
  Net families removed here are zero.
  Stock Rattle passed in 370 s and the original cartridge returned
  `screen: proved` in 496 s. All 291 regenerated inputs matched SHA-256
  `046f4a60005f187caa5beb74045f2df7f635c79de1e41791b33a530af4d93a69`.

### Reload and row identification

* [StripPins](StripPins.antt) defines a row by the WSYNC write with
  data 7 or 10 and the following read at 0x11DE including retries.
  [TimerWrites](TimerWrites.antt) identifies a reload by a write of
  33 to 0x296. The proof gives the first such write strictly after
  the row. The lane byte is read at the marker and its race state
  is read at that reload. A disqualified or unfinished lane is
  excluded from the finish implication.
* The cartridge check now verifies routes in the closed instruction
  graph. [StripLive](StripLive.antt) uses their descending labels
  and a secondary counter at DEY and BPL, including Y wrapping to
  255. The startup position check now reaches TOP at instruction
  1,183. The proof includes writes before the first picture.
  The statement of the older frame consequence remains available.
* This removes the manual frame choice from `cold-receiver`.
  The 17 counted electrical and reception families remain. In
  particular the physical register contacts are still needed for a
  decoded score. Setup and the proximity test deserve separate checks.
  All 15 proof mutations failed and the restored proof passed.
  Stock Rattle passed in 426 s and the original cartridge returned
  `screen: proved` in 513 s. All 300 regenerated inputs matched SHA-256
  `db3b53c7af363d12a7bbeaff992615145c102bcb206d199d17547533f514a716`.

### Decoded numbers and palette setup

* [Broadcast](Broadcast.antt) now quantifies over any decoded number
  and its receiver time. The detector recovers the WSYNC write and wait.
  For the converse, take any physical reload and a qualified lane.
  Its unique marker fixes the setup using the last RESP0 write through
  the cutoff. [StripPins](StripPins.antt) supplies the address and
  timing from the CPU history. No choice of an instruction index, frame
  or candidate setup is required.
* The classification in [Broadcast](Broadcast.antt) uses
  [ReceiverEvent](ReceiverEvent.antt) to separate readings entirely outside
  the strip from aligned numbers and later windows following a blank.
  The last case need not encode a result for that blank lane. The
  register-switch premise and all 17 counted families remain.
  All 15 mutations were rejected and the original proof passed.
  Stock Rattle passed in 419 s and the original cartridge returned
  `screen: proved` in 471 s. All 300 regenerated inputs matched SHA-256
  `d1e8c1fb7f9bc917da2b42166f83f5abc00fd7ec9e3076568e22eaee67fe29e6`.

### Continuous CPU read law

* [CpuRead](../tools/cpu_read.py) proves the sampled read circuit
  for each clock from seven consecutive transitions and the clock
  contacts. The same `Chip` law covers each adjacent pair from the
  acquisition origin onwards. [Broadcast](Broadcast.antt) restricts it
  to the reset interval and translates it to the running origin.
  No separate read network, skipped transition or opcode condition
  is required. `HeldCircuit` and the instruction proof still remain.
* During the low phase the branch data line may move. Ten branch
  signals use the last low sample. The proof connects the other
  required taps to the middle low sample and propagates the feedback
  to the next high. The observation for the late bypass uses node 323
  on that high. [ReadDirection](ReadDirection.antt) obtains the
  intermediate wire from the proof.
* The switch law remains an assumption. Its generated table has 142
  storage sites and 700 guarded keeper clauses. The new storage taps
  have a single clock-controlled channel. At 1373 either old 248 is
  low or old 862 is high, with 943 now off. At 559 and 1176 the new
  clauses require 943 off on both sides. A separate netlist decode
  matched all 3,220 channels. No mismatches occurred on 61,745,841
  consecutive simulated pairs, with 14 keeper clauses unexercised.
  Settled audit windows passed including arbitrary stalls. Including
  oscillating windows gives failures in m0 and the base case. These
  tests neither establish physical validity nor provide a joint history.
  All 33 proof mutations were rejected and the restored proof passed.
  Stock Rattle passed in 412 s and the original cartridge returned
  `screen: proved` in 457 s. All 301 regenerated inputs matched SHA-256
  `d6c7d78f0fdc04832b0a07ef8d08f8455b682231edd73e5ca0249b7e3482c170`.

### Held fetch and vector feedback

* [CpuRead](../tools/cpu_read.py) now proves `HeldFetch.Circuit` on every
  running CPU clock. The only levels supplied to its input network
  are the external RES, IRQ and NMI contacts 159, 103 and 1297 at the
  high sample. These replace one family, with zero net reduction.
  In particular the proof does not assume that an instruction
  completes or that a read eventually stops stalling.
* [CpuSilicon](../tools/cpu-cells.py) has 156 storage sites and 710
  keeper clauses. The proof uses both feedback directions at 698,
  retention at 330 and 1032, and low-phase retention at 799 and 1252.
  The 1693 transfer uses the actual feedback through 264 and 1312
  for each successive sample. All eight predecode transfers use the
  same data samples and clock. This is not the instruction driver.
* All 35 mutations were rejected. All 3,220 channels matched the raw
  decode. The rules passed 76 startup runs, 2,724,772 pairs and five
  negative controls. The full simulated run passed 61,745,841 pairs
  with 18 keepers unexercised. All 772 audited clauses passed settled
  windows. Including oscillating windows still gives three failures
  in m0 and four in the base configuration.
  Stock Rattle passed in 350 s and the original cartridge returned
  `screen: proved` in 489 s. All 301 regenerated inputs matched SHA-256
  `259a96bdd4a45c383066a8b6d65f947d1badd95062e8f64437999307faf02e77`.

### A common TIA switch law for pads and display

* [TiaNetwork](../tools/terminals.py) reads all 4,535 switches in the
  pinned 2,660-node netlist. It enumerates conducting routes and
  charge storage for 298 single-gate plates, 171 feedback loops and
  121 pairs. The level and retention rules remain physical premises.
  They do not select a score, lane, CPU instruction or setup.
* [Broadcast](Broadcast.antt) uses the initial part of one trace for
  the pads. Its suffix supplies all the register probes for both
  lanes. The proof shows that the first sample of a suffix satisfies
  the static law with no fictitious prior state. The two-lane frame,
  row and calibrated decoder conclusions use those probes directly.
  Earlier local results keep their conditional interfaces.
* The independent trace audit passed all 61,745,188 beam samples and
  the transition from sample 653 to 654. Unconditional single-gate
  retention would fail 102,117 times and unguarded pair retention
  4,468 times. Applying the proposed pair law before acquisition
  fails at sample 8 on 431, 695, 1446 and 1641. The proof starts
  this law at acquisition plus 12 and still needs the earlier
  divider and reset assumptions. All nine netlist and eighteen
  integration mutations were rejected and the originals passed.
  Stock Rattle passed in 431 s and the original cartridge returned
  `screen: proved` in 482 s. All 302 regenerated inputs matched SHA-256
  `2f0af9f03c154625f91ddc01347afd661c37dc6690ca99ac08dd192dc7d6412d`.

### Clock acquisition from the raw samples

* [TiaClock](TiaClock.antt) derives the gated CPU and horizontal
  divider laws, including both intervening half-periods and RSYNC,
  from the TIA switches. The oscillator alternates low then high at
  raw samples 1 and 2 and every pair thereafter. No CLK0 level is
  required at sample zero. [CpuRead](../tools/cpu_read.py) derives
  the 21 phase equations and four output equations directly from
  paths to the rails. Ground, PH0 and CLK2 remain external.
* Both chips use their current snapshot as the predecessor only at
  zero. This applies the static restrictions at startup without
  prescribing a charge on a floating node. Thereafter both use
  consecutive samples. This extends the span of the laws and
  trades two internal circuit families for two pin families. The
  net count is unchanged.
* Twelve endpoints of six player serial pairs use their clock and
  inhibit levels at both ends. The rule allows a handoff while the
  clock is high at both samples unless the inhibit stays asserted.
  This narrow change to the feedback rule resolves the four observed
  sample-8 failures. It is still a physical assumption. The corrected
  proof includes the very first row and all reset transitions.
* The simulated oscillator and both clock wires matched across
  61,745,841 transitions and the full TIA audit passed. Three
  single-bit oscillator mutations and 42 formal mutations failed
  and all restorations passed. This test does not certify switching
  during an oscillation or imply the early RSYNC condition.
  Stock Rattle passed in 407 s and the original cartridge returned
  `screen: proved` in 481 s. All 303 regenerated inputs matched SHA-256
  `7bf2de51d49a1442aa3cd56aab368b099ef6c9ec8c10772b572cd1c2d9dc9361`.


### Board contacts and reset pulse

* [BoardNet](BoardNet.antt) gives a single list of 25 physical contacts
  with their sampling rules. A low CPU phase witnessed after time zero
  enables direction and data transfers on later high phases. The TIA
  write decoder selects driven data. RDY connects at the same sample.
  The clock proof supplies the earlier low phase before the bus is used.
  An opening high alone cannot justify a direction transfer.
* Five assumptions (`ClockLeads`, `Harness`, `Asserted`, `Release`,
  `Enabled`) are derived from two rules closer to the physical pins.
  These rules cover additional samples. They remain assumptions.
  The reset waveform is low from raw sample one up to the release
  at the acquired origin plus 33 plus six times the extra clock count.
  The level at zero is free.
* The simulated capture matched the rails, RDY, interrupt and reset
  pins for 61,745,842 samples, both clocks for 61,745,841 transitions,
  addresses for 30,872,921 high phases, direction for 30,872,918 and
  each driven data bit for 1,924,332 transfers. All 33 proof mutations
  (25 contacts, four guards and four timing changes) failed. The
  restored proof passed.
  Stock Rattle passed in 420 s and the original cartridge returned
  `screen: proved` in 506 s. All 304 regenerated inputs matched SHA-256
  `be0a2f19e308e03dacdd895d42980e724f1ad935c7f169c099fb21cd2e47849f`.


### Recovery from an opening RSYNC write

* [ColdEdges](ColdEdges.antt) proves a falling edge in each of two
  early windows, 1–7 and 9–15, even with arbitrary initial charge.
  Two earlier falls under reset force a read. [ColdPins](ColdPins.antt)
  connects CPU direction to the TIA register-three strobe after a
  falling edge and two low samples. The old quiet interval need not hold.
* [ColdOrigin](ColdOrigin.antt) examines the early strobe at samples
  3–18 up to the original acquisition bound. With no such strobe the
  index stays zero. Otherwise acquisition uses the suffix starting
  at 16. All switches remain constrained from raw sample zero.
  Release uses the absolute offset plus the origin on that suffix
  plus 33 and six times the extra clock count. `unchanged` proves
  agreement on every formerly quiet opening.
* An alternate simulated initial state wrote with AB0 and AB1 high
  at samples 3 and 9. RSYNC was high at 11 and 12. Acquisition moved
  from 186 to 462, with release at 609 in both cases. A 10,202-row
  joint check including the join to the saved suffix found no CPU,
  TIA or contact mismatch. Two deliberately damaged rows were caught.
  This exercises an opening excluded before and gives no witness for
  all remaining premises over an infinite history. Fifteen proof
  mutations failed and the restored version passed.
  Stock Rattle passed in 487 s and the original cartridge returned
  `screen: proved` in 482 s. All 307 regenerated inputs matched SHA-256
  `df26f6771aec2f178451b7f865b6cd435bc112714a8c9f0d1162b9bb28fc7230`.


### All 256 iterations of the clearing loop

* [CpuLoopWalk](CpuLoopWalk.antt) and the [generated switch proofs](../tools/cpu_loop.py)
  cover the indexed store, stack update, increment and conditional
  branch. A stalled read first enters the retry state, can retry any
  number of times and then advances on the accepting sample. The
  generated cases include the final carry and untaken branch.
* The first frame comes from the entry proof. [Broadcast](Broadcast.antt)
  derives the first wait using the earlier writes and reaches the
  mirrored wait at iteration 66 before using its timing to derive the
  whole loop. This avoids assuming the loop to establish its own RDY.
  `LoopWires` remains an internal conclusion.
* The CPU switch premise expands from 156 to 178 stored nodes and
  from 710 to 854 keeper clauses. The 144 extra clauses constrain
  single-channel plates gated by 943, with guards on prior RDY or
  node 539. These are local electrical obligations over the whole
  trace. Counting one fewer family measures the removal of a separate
  instruction-specific premise. Physical validity remains open.
* An independent parse checked all 1,725 rows and 3,220 distinct
  channels. All 76 startup captures (2,724,772 pairs) passed, including
  detection of five negative controls. All 61,745,841 race transitions
  passed, with 28 keeper clauses unexercised. The alternate RSYNC
  opening passed again. Sixteen formal mutations failed, including a
  wrong retry index, wrong branch byte, short induction and wrong
  seed. The restored build passed.
* The keeper audit, including arbitrary stalls in m0, found zero
  violations on settled windows. Counting oscillating windows produced
  three failures on m0 and four on the base data. The diagnostic
  also checked the added single-gate sites under their isolation guard.
  None of these finite tests proves the switch model.
  Stock Rattle passed in 512 s and the original cartridge returned
  `screen: proved` in 481 s. All 321 regenerated inputs matched SHA-256
  `b460e313a48d2637dba6bacc6e16419cd51fffffaad5821f91a194709df98d02`.


### All six reset-release phases

* [Broadcast](Broadcast.antt) now takes an arbitrary count of extra
  raw samples beyond `earliest-reset`. That threshold is the chosen
  opening offset plus the origin of the suffix plus 28. The old
  releases were aligned to a single phase. `reset-offset` covers
  every raw index at or above the threshold. `sampled-release` proves
  the corresponding CPU cycle is unique, and `reset-aligned` agrees
  with every prior aligned release. `reset-limit` proves 546 samples
  suffice regardless of initial state. This is a sufficient duration,
  not a claim about the power supply of a physical console.
* The proof uses the low and high values on the two sampling phases.
  It leaves the intermediate samples free in the CPU reset argument.
  The integrated check rejected nine mutations including both changes
  of the low sampling bound. One stronger input still allowed the
  local reset lemma but broke its caller. The restoration passed.
* The external pulse remains an assumption. Very early release can
  produce a different vector. In a simulated history with release at
  64 a single changed initial TIA bit at node 953 gave writes at
  321 and 413. Their separation of 92 cannot be six times any whole
  number of CPU cycles. A single change to the wait count cannot fix
  that case. It needs an argument for nonuniform initial clocks before
  using the current fixed-period CPU relation. No family was removed.
  Stock Rattle passed in 443 s and the original cartridge returned
  `screen: proved` in 444 s. All 321 regenerated inputs matched SHA-256
  `a022663ec838ece159d739874c0f091186e28db685f0e7f6450dd104e6ed35ba`.


### Derive the socket from physical address and data contacts

* [MemoryBoard](MemoryBoard.antt) gives a rule for the 128 rows of
  eight bits. A falling PHI2 edge with A12 low, A7 high, A9 low and
  R/W low updates the selected row regardless of RDY. Other bits
  hold. An accepted RAM read receives the eight selected bits.
  The cartridge drives accepted reads with A12 high using A0 through
  A10. The rule leaves other reads open. The suffix argument includes
  the effects of writes during reset. [Erase](Erase.antt) shows why
  the initial memory image makes no difference after clearing.
* This replaces a CPU-cycle response with a raw device law, including
  obligations on earlier edges. It still costs one family. The local
  Sim2600 model uses emulated RIOT memory. It cannot establish the
  transistor implementation of the RIOT.
* A diagnostic checked 61,745,842 raw samples. It found 10,290,973
  falling edges, 138,640 selected writes, 6,186,098 accepted cartridge
  reads and 1,013,290 accepted RAM reads. It caught flipped RAM and
  cartridge bits at samples 27 and 651. Thirteen formal mutations
  failed and the restoration passed. The diagnostic concerns one trace.
  Stock Rattle passed in 473 s and the original cartridge returned
  `screen: proved` in 564 s. All 322 regenerated inputs matched SHA-256
  `38c78df23e3c91a11c8850540d3404d27df07a74bb5d39af2048a89e63ca424f`.


### Reads before a row has been written

* `Installed` now permits two different replies to repeated reads of
  an unwritten row. The RAM read rule needs an earlier write to that
  very row. The cartridge proof handles the opening on its own.
  The clearing proof supplies an earlier write for every row, and
  the CPU gets the full memory contract from instruction 1,028 on.
  This weakens one family without changing the count.
* Of the 1,013,290 accepted RAM reads in the diagnostic, 104 were
  before the first write to their row. Changing those replies, or
  changing ignored and stalled reads, passed the device check.
  Altering the first subsequent RAM read at 18,267 failed, as did
  altering the cartridge read at 651. Altering the first RAM store
  at 9,831 was detected at 18,315. The restoration passed. All
  seventeen formal mutations failed and the original proof passed.
  Stock Rattle passed in 608 s and the original cartridge returned
  `screen: proved` in 476 s. All 322 regenerated inputs matched SHA-256
  `ede265af71ecec1179e62e212f7c0ca234f0111e46abddc57b9faf2957d0101f`.
