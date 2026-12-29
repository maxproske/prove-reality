# Could we borrow the black hole?

**Yes to the mass. We still need to check the address.**

The [first machine](BLACKHOLE.md) needed a living room that could
withstand nearly five million g. The [spinning version](BORROW.md)
put the whole room in free fall, but sent a watch straight through
it at every meeting. The cheapest of those designs still needed
about 2,669 solar masses.

Move Todd to a different orbit. Now nobody has to meet. Put the TV
and Atari in the outer cabin, send a tiny watch around the inner
track in the opposite direction, and fire **two flashes** inward.
The first starts the watch. The second stops it. Both take exactly
the same time to get there. The watch measures 5.51 seconds while
the cabin measures 5.57.

A mass just over **8.35740595 Suns** will do. The hole can have zero
spin. The original TV still says **5.57**. This is the point where
we should [stop buying black holes](HUMAN.md).

## Two objects on the shopping list

Borrow the reported mass of [Gaia BH1](https://arxiv.org/abs/2312.05313)
or [Gaia BH3](https://arxiv.org/abs/2404.10486). Start with the
centre of each published estimate. The two examples below are
rounded numerical illustrations, using a 2 m cabin.

| Mass in Suns | Relative turns | Watch radius | Cabin radius | One-way coordinate delay | Cabin tide | Watch tide |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 9.27 | 12 | 1,889 km | 128,928 km | 424 ms | 0.0023 m/s² | 7.38 m/s² across 2 cm |
| 32.70 | 4 | 6,103 km | 61,383 km | 185 ms | 0.075 m/s² | 3.87 m/s² across 10 cm |

[BorrowSolve](BorrowSolve.antt) covers **every mass** from 9.17
through 9.37 and from 31.88 through 33.52. You can retune the radii
after measuring the mass. Those ranges represent the quoted
uncertainties, not hard bounds on the actual objects. The orbit
model uses an isolated, nonrotating hole. Both candidates are in
binaries. Their real spins, companions, gas, radiation, transport
and launch conditions still matter.

Both ideal trajectories are in free fall. [BorrowOrbit](BorrowOrbit.antt)
checks the circular orbit equations and positive margins for radial
and vertical stability. The radial coordinates differ by at least
10,000 km. The [linear tidal model](BorrowLoad.antt) limits stretching
across the cabin to 1.5 m/s² and across a 2 cm watch to 9.1 m/s².
For four turns the watch can span 10 cm at up to 4.5 m/s². These are
engineering budgets. Survival of a real person and the hardware
requires more than a bound on tidal acceleration.

## Do both flashes hit?

Use the [Schwarzschild circular orbit laws](https://sites.science.oregonstate.edu/physics/coursewikis/GGR/book/ggr/ocircle.html)
and the [same tidal law as the first free-fall design](BORROW.md#what-did-the-checker-calculate).
Write μ = GM/c³ in seconds, with radii x for the watch and y for
the cabin in units of GM/c². In coordinate time t a clock at radius r
ages by τ and sweeps a positive angle θ in its own direction.

    r τ² = (r − 3) t²                (μ θ)² r³ = t²
    differential acceleration over L metres = L (2 + 3/(r − 3)) / (μ² r³)

Put the cabin at angle zero for the first emission. For the first
arrival put the watch at angle zero. This fixes its initial phase.
[BorrowRay.travel](BorrowRay.antt) constructs a radial light path
and integrates the [radial null equation](BLACKHOLE.md) between
the two radii. Any solution along that radial path has travel time

    D = μ [y − x + 2 ln((y − 2)/(x − 2))].

For the second emission the cabin has moved through b radians.
At the second arrival the watch has moved through −a. The design
requires a + b = 2π n. [BorrowFlash](BorrowFlash.antt) proves the
sines and cosines match, for any whole n. The two arrival times
are D and t + D regardless of the light rays' time origins.
The watch's nonnegative proper duration is uniquely 5.51 seconds.
No subtraction of a reaction time or delayed start enters the result.

As in the [original experiment](BLACKHOLE.md), the cabin interval
is set to the **printed** 5.57 s. The stored 5.5778 and elapsed
CPU ticks are separate quantities. This is an experiment about
clocks. [BorrowReport.checked](BorrowReport.antt) also retains the
[original screen result](SkyFinish.antt) for the cartridge. Neither
a different clock nor an unobstructed faithful view turns the
settled seven into a one.

## How small can the hole get?

Set q = √(x/y). The watch goes around faster. The outer angle is
q³ times the inner angle. Eliminating the common coordinate time
gives the following equations, with mass m measured in nominal solar
mass parameters and μ proportional to m.

    R = 3 × 5.57² / (5.57² − 5.51²)
    x = R − (R − 3) q²                 y = x/q²
    5.51² (1 + q³)² = (2π n μ)² (x − 3) x²

[BorrowInverse](BorrowInverse.antt) derives these relations from
arbitrary pairs satisfying the clock and motion equations. The
lower bound allows both radii all the way down to 6. It assumes
only the inner watch's 2 cm differential limit of 9.80665 m/s².
The construction also has to keep Todd's cabin within budget.

* For up to thirteen turns the limiting mass occurs at thirteen
  with q approaching zero. Solving at zero gives a value between
  **8.35740594 and 8.35740595**. A finite outer orbit has q positive
  and requires strictly more mass.
* For fourteen turns or more, [BorrowFloor](BorrowFloor.antt) shows
  the tidal constraint forces at least 8.357407 solar masses.
  Allowing any number of turns cannot beat the thirteen-turn limit.
* [BorrowEdge.approach](BorrowEdge.antt) constructs a solution at
  every mass strictly above the first limit through 8.4. The proof
  uses a continuous polynomial and a sign change. It needs no
  rounding of a numerical root.

The cost is an **infimum**. Taking the limit sends the cabin and the
light travel time to infinity. This prices only the mass of the hole
in this two-pulse, opposite-direction, stable circular Schwarzschild
experiment. Changing the watch size, orbits, signal geometry or
definition of cost changes the problem.
