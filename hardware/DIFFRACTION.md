# How big a telescope do I need to see the decimal point from the Moon?

**About 331 km across for yellow light.** Blue gets away with
about 258 km. That's the diameter of an ideal filled circular
aperture at the [Rayleigh criterion](https://openstax.org/books/university-physics-volume-3/pages/4-5-circular-apertures-and-resolution)
for two points on the TV, at a range of 384,400 km.

I picked the top left of the dot and the bit of empty space
right above it. The [proof about the ball](AiryReport.antt)
checks which is ink and which is paper on every recorded clock.
Their nominal centres are 0.8 mm apart. Both are luminous.

This uses a diffraction model for angular resolution. It assumes
ideal focus, a clear path and a uniform circular aperture. There
are no claims here about building the telescope, compensating for
wavefront curvature, imaging through the atmosphere or keeping the
two planets in the right place. The [light collection](PUPIL.md)
and [counting experiments](PHOTONS.md) are for a **4 mm**
opening, even when the observer is on the Moon.

## Move the TV five metres away

Keep the same two points and the 4 mm opening. At five metres
**the blue component passes and the yellow component fails**.
Both colours come from the same electron impacts. The shorter
wavelength makes a smaller diffraction pattern.

| Two point sources on the model CRT | Yellow, 565 nm | Blue, 440 nm |
| --- | ---: | ---: |
| All distinct nominal centres pass through | 4.628 m | 5.943 m |
| The pair at the top of the dot fails from | 4.644 m | 5.963 m |
| All distinct landing centres pass through, even with steering errors | 3.690 m | 4.739 m |

The guarantees start at three metres. The first and last rows
range over all distinct pairs of the **320** positions.
[AiryGrid](AiryGrid.antt) uses the actual tilted raster of
[BeamScan](BeamScan.antt). [AiryBeam](AiryBeam.antt) also permits
independent launch times anywhere in each 100 ns window and the
original ±0.59 µT steering errors. Each impact stays within
0.349 mm horizontally and 0.081 mm vertically of the intended
centre. The resulting minimum spacing is 0.638 mm.

**There is a catch even at three metres.** A beam spot has width.
Take the paper sample immediately to the left of the dot.
Follow the right edge of its spot to the end of its exposure,
then the left edge of the ink spot at the start of its exposure.
[AiryEdge](AiryEdge.antt) constructs continuous paths for
those edges on the nominal tube. Their squared separation is at
most 0.133 mm². That pair fails the criterion in *both* colours.

The Rayleigh criterion compares the peak of one point image with
the first dark ring of another. It isn't a theorem about the
readability of a word, how to deblur a noisy photograph, or how
well a human can see. It neither rules out distinguishing closer
points statistically nor guarantees that a counter collects
photons from just one position.

## Where does 1.22 come from?

I wanted to see if I could get the number out of the mathematics
without putting it in. The physical starting point is the
[scalar Fraunhofer model of a circular aperture](https://www.classe.cornell.edu/~hoff/LECTURES/09S_510/O3/Fowles.pdf#page=7).
Each element of a uniformly illuminated disk contributes a complex
wave. Its phase varies linearly across the disk. Choose the
direction of that variation as the horizontal axis and rescale
the disk to unit radius. Let $x$ be the phase at the right rim
relative to the centre.

At horizontal position $\sin t$ the chord has length $2\cos t$
and the width element is $\cos t\,dt$. Add the two chords at
$\pm\sin t$. Their imaginary parts cancel. Their cosines agree.
[AiryWave](AiryWave.antt) checks both facts, sums the amplitudes
and squares the result. In terms of the auxiliary integrals

$$ F_p(x)=\int_0^{\pi/2}\cos^p t \cos(x\sin t)\,dt, $$

the total real amplitude is $4F_2(x)$ and the intensity in these
units is $16F_2(x)^2$. On axis the amplitude is exactly $\pi$.
The index in [AiryDisk](AiryDisk.antt) is $p-1$.

### Find the first dark ring

[RealParameter](RealParameter.antt) proves a rule for
differentiating under a Riemann integral using a uniform
quadratic remainder. [AiryMotion](AiryMotion.antt) verifies its
hypotheses on the whole rectangle. Two integrations by parts in
[AiryParts](AiryParts.antt) give

$$ (p+1)F'_p(x)=-xF_{p+2}(x),\qquad
   (p+2)F_{p+2}(0)=(p+1)F_p(0). $$

For the first identity differentiate $\cos^{p+1} t\sin(x\sin t)$
with respect to $t$. For the second, differentiate
$\cos^{p+1}t\sin t$. The endpoint terms vanish in both cases.

The constant $F_p(0)$ bounds $F_p(x)$ above. Each application of
the derivative relation gives a bound in the opposite direction.
[AiryPolynomial](AiryPolynomial.antt) checks the recurrence of
the finite polynomials. [AiryBounds](AiryBounds.antt) proves
they enclose the actual integral throughout $[0,4]$. There is
no assumption about truncating an infinite Bessel series.

[AirySigns](AirySigns.antt) uses degrees 30 and 28 to bracket
a sign change. [AirySlope](AirySlope.antt) proves $F_4$ stays
positive, excluding a missed earlier root. A contraction on
the tiny bracket [constructs the root](AiryNull.antt) and
establishes uniqueness. The same [root finder](RealRoot.antt)
previously timed [a leaking CPU node](CHARGE.md).

$$ 3.83170597020751 \le x_0 \le 3.83170597020752. $$

[RealPi](RealPi.antt) brackets the defining cosine zero of the
library's $\pi$. The resulting diffraction factor is

$$ 1.2196698912664 \le x_0/\pi \le 1.2196698912666. $$

There is even a proof that the intensity at $1.22\pi$ is **nonzero**.

## What about the angle of the TV?

The score is off to the side. Write $P,Q$ for two points on
the panel and $d$ for the distance straight out from its centre.
Take the vectors of direction cosines parallel to the aperture,
$P/\sqrt{d^2+|P|^2}$ and $Q/\sqrt{d^2+|Q|^2}$. Denote their
squared separation by $V$ and the squared spacing on the panel
by $G$. [AiryAngles](AiryAngles.antt) proves, for coordinates
within ±100 mm and $d\ge3000$ mm,

$$ \frac{d^2-40000}{d^2+20000}G \le d^2 V \le G. $$

The [resolution test](AiryLimit.antt) uses rim phase
$\pi D\sqrt V/\lambda$ for aperture diameter $D$ and wavelength
$\lambda$ in the same units. It checks the equivalence to the
squared-length inequality used to get the distances in the table.
[AiryOrbit](AiryOrbit.antt) keeps the perspective correction even
at lunar distance.

| Wavelength | Fails at or below | Passes at or above |
| --- | ---: | ---: |
| 565 nm | 331,119.031255 m | 331,119.031256 m |
| 440 nm | 257,862.608411 m | 257,862.608412 m |

Those last digits measure the precision of the calculation for
the specified dimensions. The dimensions themselves are model
inputs. The proof starts at the scalar aperture integral and the
angular imaging law. Maxwell's equations, lens manufacture and a
survey of the actual living room are still outstanding.
