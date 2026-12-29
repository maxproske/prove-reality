# Where do I put the Atari relative to a black hole?

**Park it 38,903 km from the centre.** Let go of the driver.
Give the driver a tangential speed of 43,884 km/s relative to
the console first.

Pick a nonrotating black hole of about 541 solar masses. Set
both watches to zero as the driver passes the TV. On the first
return, compare them side by side.

| Clock | Seconds |
|---|---:|
| Hovering with the Atari | 5.57 |
| Orbiting with the driver | 5.51 |
| Schwarzschild coordinate time | 5.6881016… |

The orbit is stable in the radial effective potential. The
driver is in free fall. **The Atari weighs almost five million
times as much as usual.**

These are ideal clocks. The construction specifies a local
duration equal to the printed number. On an actual [timed
replay](../RIOT.md), the start and finish events you pick
matter even without gravity.

## One lap

Use the [Schwarzschild metric](https://ocw.mit.edu/courses/8-033-relativity-fall-2006/5dae4a0c2d69b367951ddea5e17a2cea_schwarzschild.pdf#page=1)
outside an uncharged spherical mass. Write L for the horizon
radius, r for the circumference divided by 2π, x = r/L, and
f = 1 − 1/x. Work on the equator. Let t be elapsed coordinate
time and s the arc length divided by c. For the stationary
clock h and [circular geodesic](https://bohr.physics.berkeley.edu/classes/139/s14/solutions/PS8sol.pdf#page=1)
clock w, the fixed-radius equations are

    h² = f t²
    w² = f t² − s²
    t² = 2 x s²

[HoleGeo.path](HoleGeo.antt) builds the linear clock and angle
traces. It differentiates the squared interval with respect to
a change in radius, keeping the time and angle rates fixed.
The derivative vanishes on the driver's path and is positive
for the stationary clock. The time and angular momentum factors
are constant along the orbit. [HoleLap.first](HoleLap.antt)
uses the real sine and cosine to rule out meeting partway
around the circle.

[HoleOrbit.required](HoleOrbit.antt) eliminates the coordinate
time. We need 2(x − 1)(h² − w²) = h², which fixes
x = 323545/13296, about 24.334. The local speed s/h is the
[flat-space answer](WATCH.md). One lap fixes 2πr = cs. Using
the [checked enclosure of π](RealPi.antt), [HoleScale](HoleScale.antt)
gets

- r between 38,903,290.83 and 38,903,290.85 m,
- L between 1,598,720.904 and 1,598,720.905 m,
- GM between 541.3428809 and 541.34288097 times the
  [IAU nominal solar mass parameter](https://www.iau.org/common/Uploaded%20files/IAUGA2015-Resolution-B3-recommended-nominal-conversion.pdf#page=3).

Those tight bounds concern the exact design inputs. They carry
no information about the precision of an astronomical measurement.

[HoleWell.gap](HoleWell.antt) checks the [radial potential](https://cosmo.nyu.edu/yacine/teaching/GR_2018/lectures/lecture22.pdf#page=2)
V(z) = (1 − z)(1 + jz²) at the orbit's squared specific angular
momentum j in horizon units. With z = L/r and u the value on
the orbit, V(z) ≥ V(u) + 5(z − u)² throughout 0 ≤ z ≤ 1/2.
At z = 0.99 the potential has already fallen below the minimum
on that interval. Local stability gives no guarantee against a
large enough kick.

[HoleSupport](HoleSupport.antt) uses the [proper acceleration of a
stationary observer](https://www.astro.princeton.edu/~jeremy/heap.pdf#page=64),
c²/(2xr√f). It puts the required acceleration between
48,475,638 and 48,475,639 m/s². Doing n laps in the same
time multiplies the load by n. Enlarging the one-lap system
until the console feels at most 9.80665 m/s² stretches the
race to **at least 318 days**.

## Can I just sit still?

Yes. Put the Atari **higher** than the spectator. [HoleTower.higher](HoleTower.antt)
proves the direction of the [clock effect](https://w.astro.berkeley.edu/~stahler/AY7B/L4.pdf#page=1).
Use a different pair of stationary clocks, at x = 303601/6648
for the TV and x = 310249/13296 for the seat. The TV sends
two pulses 5.57 seconds apart. The spectator receives them
5.51 seconds apart. The same local ratio works for any mass.

Follow an [inward radial ray](https://people.tamu.edu/~c-pope/GravPhys2025/grav-phys2025.pdf#page=151)
backwards from the seat. Use s = log((x − 1)/(seat − 1)) as
the parameter, with seat in horizon units. This time s is
dimensionless. In units of L/c, the time along the ray obeys

    (x − 1) dt/ds = x dx/ds
    x(s) = 1 + (seat − 1) exp(s)

[HoleRay.flight](HoleRay.antt) constructs the solution
x − seat + s and proves every smooth solution in that parameter
has the same travel time. At the TV the excess radius doubles,
so the extra term is log 2. For the mass above the total
coordinate delay is between 122.798278 and 122.798280 ms,
including 3.696 to 3.697 ms from the logarithm.

[HoleLink.read](HoleLink.antt) allows two independent solutions.
The delay cancels. Every interval shrinks by the same factor
551/557. Applied to successive wave crests, the 440 and 565 nm
[phosphor lines](LIGHT.md) arrive at about 435.260 and 558.914 nm.

## What happens to the 7?

[HoleReport.checked](HoleReport.antt) keeps the same crossing
and both receiver paths. If you set the local interval by the
printed time, the stationary spectator measures **at least 5.51 s**.
If you use the full four-place game time, it's **at least
5.517715 s**. In the one-lap experiment any qualifying printed
time giving a wristwatch reading of 5.51 or less requires
x ≤ 323545/13296.

Put a single ideal transmitter at the TV and have it pulse at
the impact times of the [320 samples](RASTER.md).
[HoleGlass.relay](HoleGlass.antt) constructs the link and
proves every pair in scan order arrives at least 176.26 ns
apart. This says nothing about imaging an extended screen
through a gravitational lens. It assumes local time tags are
available at one point. No link budget, survival of the
hardware, stress in the support, self-gravity or back reaction
is modeled. The metric and orbit equations are physical inputs.
The game still draws its own digits.

## Could the Atari fall too?

[Put the driver and Atari together and send a watch the other
way](BORROW.md). Spin breaks the symmetry. Both paths can be
stable and in free fall, and both clocks can keep the original
readings. There is still a price for making the hole smaller.
