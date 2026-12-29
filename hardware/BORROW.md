# Can Todd take the Atari with him?

**Yes, in the point-clock model.** Put Todd, the Atari and the TV in
one freely falling cabin. Send a wristwatch the other way around a
spinning black hole. At their third meeting the cabin has aged 5.57
seconds and the watch has aged 5.51. The TV still says **5.57**.

This is the first cost cut, and the reason to keep looking. Any recipe
for a different *settled digit* has to do something to the game or to
the light. A different clock reading alone loses the challenge.

## What happened to the five million g?

The [first design](BLACKHOLE.md) held the Atari stationary. The
support had to provide 48,475,638 to 48,475,639 m/s². Squeezing
two laps into the same time halves the mass and doubles that load.
[HoleSupport.laps](HoleSupport.antt) scales it for any lap count.

Let both clocks fall instead. Opposite circular paths at a common
radius around a nonrotating hole are mirror images. They age equally.
Spin breaks that symmetry. A pair of circular paths around a Kerr hole
can meet again having aged by different amounts, with **zero support
acceleration** on both ideal trajectories.

Free fall leaves tides. A useful engineering question is how hard the
hole tries to pull the two ends of a cabin apart. Allow 9.80665 m/s²
of differential acceleration across two metres. This is a chosen
budget. It is not a medical or structural certification.

| Compare on meeting | Solar mass parameters | Radius, km | Across 2 m in the cabin, m/s² | Across 2 m going the other way, m/s² |
|---:|---:|---:|---:|---:|
| 1 | 8,006.40 | 161,831 | 1.08 | 1.24 |
| 2 | 4,003.20 | 80,915 | 4.30 | 4.96 |
| 3 | 2,668.80 | 53,944 | 9.68 | 11.15 |

Two full cabins can afford the second meeting. **Send just a 10 cm
watch** on the other track and the third works. The gradient across
the watch then costs under 0.56 m/s². The fourth breaks the budget
even on Todd's side. [KerrLoad.twice and pocket](KerrLoad.antt)
check the cutoffs, including every larger count, for this one choice
of spin and radius in gravitational units. These are separate designs
with the same two clock readings. Waiting another lap around a fixed
hole changes both readings.

The ideal trajectories intersect. An actual rendezvous would need
clearance, for instance a small difference of orbital radius and
an optical comparison at conjunction. That changes the exact solution.
We haven't solved injection, radiation, the tidal response of finite
bodies, rendezvous clearance or the trip home.

## What did the checker calculate?

Use the [equatorial Kerr circular orbits](https://the-center-of-gravity.com/documents/86/Bardeen-Press-Teukolsky_Rotating-Black-Holes-Locally-Nonrotating-Frames.pdf#page=3)
and compare [two oppositely directed clocks](https://homepage.villanova.edu/robert.jantzen/research/articles/bjchapter-2002-ruggiero.pdf#page=8).
Write μ = GM/c³ in seconds, x for the Boyer–Lindquist radius in units
of GM/c², χ for dimensionless spin and k = χ/x^(3/2). Set
B = n π μ x^(3/2). Take the positive sign for the cabin.

    t  = B (1 − k²)
    τ± = B (1 ∓ k) √(1 − 3/x ± 2k)

Pick k = 1/52. Squaring and dividing eliminates the mass.
[KerrPair.clocks](KerrPair.antt) checks the exact solution
x = 3191106360/233124299, χ between 0.97392 and 0.97394.
The two clocks travel 51/104 and 53/104 of a turn per meeting.
Their relative angle winds once. The proof reuses the old first
return lemma to exclude an earlier meeting.

The radial and vertical [squared epicyclic frequencies](https://www.aanda.org/articles/aa/pdf/2005/27/aa2825-05.pdf#page=2)
in units of the orbital frequency squared are at least 0.39 and
0.93 on **both** paths. This checks linear stability. With j = ±k
the two factors are 1 − 6/x + 8j − 3j²x and 1 − 4j + 3j²x.

Use the stretching eigenvalue of the [equatorial tidal tensor](https://link.springer.com/article/10.1007/s11214-021-00818-7).
With K/r² = (1 − jx)²/(x − 3 + 2jx), the two-metre load is

    2 (2 + 3K/r²) (π n/B)²  m/s².

The orbit laws, stability test and linear tide law are physical inputs.
Rattle checks the algebra, units, square roots, π bounds and
inequalities. We still stipulate a local duration equal to the
printed time, exactly as in the original experiment. There is no claim
that a particular pair of [CPU events](../RIOT.md) is 5.57 s apart.

## Could we borrow one?

[Gaia BH3](https://www.esa.int/media/gaia-black-holes) is about
33 solar masses. At the chosen dimensionless radius that would take
roughly 243 meetings and catastrophic tides. [Sagittarius A*](https://eso.org/public/finland/blog/our-quest-for-sagittarius-a/?lang=)
is about four million solar masses. Even the first meeting takes
far too long. Neither mass fits this design whatever their actual spin.
A mass measurement alone would not identify a usable candidate.

Drop the reunion. Put the watch and the living room on **different**
tracks and [send two flashes of light](RELAY.md). Now the reported
mass of Gaia BH3 works, as does the much smaller Gaia BH1. Neither
requires spin in this experiment. The picture still says 5.57.

## Can we borrow the light from 1982?

[I picked a spot near Gamma Cephei](BRIDGEVIEW.md) for an observer
who gets a little advance notice. The extra year of travel and the
angle of the TV both change the size of the telescope.

Suppose a TV actually showed a settled result, the light escaped and
44 Julian years have elapsed in the source frame. These are thought
experiment inputs. We know of no recording recovered this way.

* The direct wavefront is now 44 light years away. [OldLight.chase](OldLight.antt)
  bounds every speed-limited path in the existing flat-space model.
  Launching from the original location now cannot intercept that wavefront.
* To receive an immediate reflection **here** after 44 years, put a
  reflector 22 light years away, in place when the light passed. A relay
  that stores the picture must be closer. A prepositioned observer
  44 light years away still has to send the result back.
* For a single 320-position exposure, the [4 mm pupil](PHOTONS.md)
  has probability at most 2.25 × 10⁻²⁹ of detecting even one signal
  photon under the project's flux cap. This bound survives arbitrary
  dependence between counts. A bigger collector changes the budget.

How big? Ask the [diffraction theorem](DIFFRACTION.md) to separate the
two nominal sample centres just above and inside the decimal point,
0.8 mm apart. [OldGlass.sizes](OldGlass.antt) brackets the aperture.

| Light | Even that pair fails through | All distinct nominal pairs pass from |
|---|---:|---:|
| 440 nm | 1,866 AU | 1,867 AU |
| 565 nm | 2,396 AU | 2,397 AU |

At 2,397 AU across, a **flat** collector receives the same on-axis
flash at its rim **128 to 129 seconds** after it reaches the centre.
Allow for the path differences before combining the light. These
bounds use the ideal focused circular-pupil criterion. They do not
certify the optics of a particular array, transmission through walls,
an unobstructed path through the atmosphere or image reconstruction.

[SkyFinish.checked](SkyFinish.antt) uses the original crossing with
both receiver paths. Any registered per-position transformation that
preserves the comparison with its transformed threshold recovers
the same 320 decisions. The recovered time is still at least 5.57.
Lensing that mixes positions, glare, and threshold errors fall outside
that statement. They are precisely where to look next.
