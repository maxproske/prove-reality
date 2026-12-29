# How long is an electron's trip to the score?

**Between 3.600 and 4.777 nanoseconds in the example tube.**
That includes accelerating from rest. The electron that draws a
decimal point spends more time crossing the tube than light would
take to travel a metre in vacuum.

[BeamScan.scan](BeamScan.antt) constructs a trajectory for each
of the [320 score positions](RASTER.md), for **every real instant**
in the middle 100 ns of a sample. It also accepts trajectories other
than the ones we constructed. A field error of up to 0.59 µT on
each transverse axis keeps the landing within 0.08 mm of the
intended spot on each axis, subject to the conditions below.

This is a design one can test. There is no evidence yet that a
particular production set meets those tolerances.

## What comes from a data sheet?

The [Philips A31-510W](https://frank.pocnet.net/other/Philips/elcoma/Philips_ElectronTubes_8_1977-05.pdf#page=175)
was a 31 cm black and white picture tube with 110° deflection.
The [voltage table](https://frank.pocnet.net/other/Philips/elcoma/Philips_ElectronTubes_8_1977-05.pdf#page=180)
uses grid 1 as reference. For our calculation take the final
accelerator at 12–15 kV and the cathode at 0–50 V above that
reference. The electron starts at rest, so the potential difference
is 11.95–15 kV. The 50 V allowance is informed by the cutoff
specification. It is a choice of operating envelope.

The nominal rest energy is 510.99895069 keV from
[CODATA 2022](https://physics.nist.gov/cuu/pdf/RevModPhys.97.025002.pdf#page=50).
For the speed bound, allow 510.998–511 keV. Use the
[SI value of the speed of light](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.330-2019.pdf#page=118),
299.792458 mm/ns. [BeamEnergy.physical](BeamEnergy.antt) bounds
the final speed between **63,000 and 72,000 km/s** over this
range of voltages and masses.

The field profile, tube geometry, gun setting, spot and timing
below are our own. The example has a flat screen. Its 150 mm
radius design disk is the domain of a steering calculation,
not a claim that a rectangular tube contains the entire disk.

## How the electron moves

[BeamMotion](BeamMotion.antt) uses the
[relativistic Lorentz force](https://pages.physics.ua.edu/staff/fabi/ph354/electro.pdf#page=124).
Write $P$ for momentum times $c$ in keV, $M$ for rest energy,
$K$ for kinetic energy, $X$ for position in mm, $G$ for the
gradient of potential in kV/mm, and $B$ for magnetic field in
tesla. For a path parameter $u$, choose a positive scale $s$.
Primes are derivatives with respect to $u$.

$$
\begin{aligned}
 t' &= s(M+K)/c, & X' &= s P,\\
 P' &= s(M+K)G + c\,B\times X', & K' &= G\cdot X'.
\end{aligned}
$$

The order of the cross product accounts for the electron's
negative charge. With these units, a tesla times a millimetre
gives a transverse momentum change of 299.792458 keV/$c$.
See also [magnetic rigidity](https://cds.cern.ch/record/603056/files/CERN-2006-002.pdf#page=138).

Differentiating gives two useful invariants. $(M+K)^2-|P|^2$ is
constant. Where the potential along the trajectory has derivative
$G\cdot X'$, $K$ minus that potential is constant as well.
A magnetic field alone can move a digit without adding beam energy.

## A complete flight

1. [Gun](BeamGun.antt). A uniform 250 V/mm field accelerates the
   electron over 51.099895069 mm. The explicit curve starts at
   rest and ends at $K=M/40$ and $P_z=9M/40$. The trip takes
   1.534–1.535 ns.
2. [Yoke](BeamYoke.antt). The next 32 mm of axial distance are
   inside a uniform transverse field with abrupt edges. The field
   can vary between electrons. It is constant during each
   electron's transit. The [chord equation](BeamArc.antt)
   $x(P+P_z)=zP_x$ accounts for motion inside the field, where
   $P$ is now the incoming momentum magnitude. The other axis
   obeys the same equation. Treating the bend as an
   instantaneous turn would change the screen position.
3. [Drift](BeamDrift.antt). At the boundary, position, momentum
   and energy agree. The last 104 mm of axial distance are free
   flight. The screen is 136 mm beyond the yoke entrance.

[BeamDuration](BeamDuration.antt) takes [Riemann integrals](RealArea.antt)
of the laboratory clock rate. The curved leg takes 0.486–0.608 ns,
the straight leg 1.580–2.634 ns. The electron's speed is constant
in both legs. The distance travelled depends on steering.

## Can the coils actually aim there?

Given a target $(X,Y)$, put $R=X^2+Y^2$. The
[inverse problem](BeamAim.antt) has a unique solution
$a\in[0,1/240]$ to

$$240a+R a^2(1-32a)=1.$$

The proof constructs the root by contraction. The half-angle
coordinates $(x,y)=(aX,aY)$ have $n=x^2+y^2\leq 1/4$.
The outgoing [unit direction](BeamDirection.antt) is
$(2x,2y,1-n)/(1+n)$. The [explicit bend](BeamBend.antt)
uses half-angle coordinates $(ux,uy)$ for $0\leq u\leq 1$.
This works on the axis too, without dividing by a field strength.

[BeamExample.hits](BeamExample.antt) supplies the curves,
derivatives, joins and exact landing. [BeamTube.build](BeamTube.antt)
joins them to the gun and proves the required field magnitude
is at most 9.6 mT. The field and the travel time belong to the
same trajectory.

[BeamFocus.focus](BeamFocus.antt) works in the other direction.
Assume the equations of motion, the entry state, the two axial
distances and a forward exit. Each actual transverse kick over
32 mm must be within 1/20,000 of the incoming momentum magnitude
of its requested value. [BeamMiss](BeamMiss.antt) bounds the
longitudinal error from conservation of momentum magnitude,
then accounts for the bend and the long drift. There is no
assumed transverse landing coordinate. The 0.59 µT tolerance
is sufficient at the example gun setting. The time interval
above is for the constructed trajectories.

## From sample number to glass

Use the nominal [VCS colour clock](https://www.stayforever.de/artikel/atari-vcs-interviews-with-joseph-decuir-and-ron-milner)
of 315/88 MHz. There are [228 colour clocks](TIA.md) or 456
half-clocks per line. A 240 mm active width gives a pitch of
1.5 mm. Choose a vertical pitch of 0.8 mm and register the first
sample at $x=-91.125$ mm, at any height between −84 and +84 mm.
[BeamScan.raster](BeamScan.antt) derives the position for a
linear sweep from the original sample index. Horizontal retrace
subtracts a line's travel. The vertical ramp keeps going.

[BeamWindow](BeamWindow.antt) allows a spot extending 0.30 mm
sideways and 0.15 mm vertically from the landing. Even with
steering error and the whole 100 ns sweep, every point lies within
0.65 mm horizontally and 0.37 mm vertically of its grid centre.
The interiors and boundaries of these rectangles are disjoint.
Successive nominal half-clock arrival windows have at least 38 ns
between them.

A physical receiver still has to select and hold the signal,
realize the fields and confine the spot. The proof does not
derive those properties from a coil winding, include space
charge, fringing fields, geomagnetism or stray light, or assert
that the other parts of a continuous scan are dark. The 100 ns
window is a specified part of the signal. The sampled waveform
alone gives no such duration.
