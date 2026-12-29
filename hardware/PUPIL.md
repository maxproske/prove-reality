# How many photons make it to the couch?

I put a 4 mm pupil three metres from the glass, facing the centre
of the tube. **Between 686 and 3,114 photon equivalents** from the
decimal point make it through the pupil in one scan of the model
TV. Only about one in 2.25 million makes it off the glass in the
right direction.

These are energies divided by the energy of a photon at each
wavelength. They're not integer counts or a guarantee that a person
can read the time. The calculation stops at the entrance pupil.
I treat the air as clear and count all the selected light headed
through that opening, whenever it arrives.

## What colour is the dot?

The numbers refer to the [six ball positions](ELECTRONS.md) in one
covered exposure with the nominal drive on the direct signal.
The [phosphor](LIGHT.md) splits 1% of the incident energy equally
between two narrow bands. The ranges allow for afterglow outside
the exposure and position on the glass.

| Mixer level | Photon equivalents emitted | Through the pupil |
| ---: | ---: | ---: |
| 84 | 1.551–1.552 billion | 686–690 |
| 96 | 2.932–2.933 billion | 1,297–1,304 |
| 108 | 4.749–4.751 billion | 2,101–2,112 |
| 120 | 7.003–7.005 billion | 3,098–3,114 |
| 156, paper only | 16.382–16.385 billion | 7,247–7,282 |

The [five palettes](TubeGrid.antt) put the dot on either side
of the background. Even with the allowed receiver and beam
variations the difference between the two rectangles stays at
least **760 photon equivalents** at the couch. [PupilCount](PupilCount.antt)
proves both sets of bounds. With the receiver controls moving, use
the contrast result. The narrower ranges in the table require the
nominal drive and direct signal.

## Why integrate a hole?

Consider a point $(x,y)$ on a flat faceplate, and a circular
opening of radius $R$ in a parallel plane $d$ mm away. Use polar
coordinates $(u,a)$ on the opening. The squared length of a ray is

$$ s = d^2 + (x-u\cos a)^2 + (y-u\sin a)^2. $$

Assume a diffuse source with constant radiance over the outward
hemisphere. [Lambert's cosine law and the solid angle
formula](https://www.dgp.toronto.edu/~elf/418/content/lectureNotesWeb/MeasuringLight.pdf#page=10)
give two projection factors of $d/\sqrt{s}$, one at each end,
and the geometric spreading contributes $1/s$. The admitted
fraction is

$$ f(x,y)=\frac{d^2}{\pi}
    \int_0^{2\pi}\int_0^R \frac{u}{s^2}\,du\,da. $$

[PupilGeometry](PupilGeometry.antt), [PupilRadius](PupilRadius.antt)
and [PupilDisk](PupilDisk.antt) construct both Riemann integrals.
As a control, [PupilAxis](PupilAxis.antt) evaluates the centred
case exactly. Integrating the derivative of $-1/(2s)$ with respect
to $u$ gives $R^2/(d^2+R^2)$ after the angular integral and the
normalization. At the couch that's **exactly 1/2,250,001**.

The score isn't centred. Every point of every accepted beam spot
lies within 100 mm of the axis in each coordinate. With
$D=d^2+2(100+R)^2$, [PupilBounds](PupilBounds.antt) proves

$$ \frac{d^2 R^2}{D^2} \le f(x,y) \le \frac{R^2}{d^2}. $$

At three metres, [the light travel time](PupilRoom.antt) lies
between 10.0069 and 10.019 ns for every ray in this calculation.
The flight uses the vacuum speed of light. The electronics model
uses its own clock.

## The beam is moving

[PupilMotion](PupilMotion.antt) proves the fraction varies
continuously as the beam sweeps across the glass. [PupilSpot](PupilSpot.antt)
supplies a path through the electron impacts of the constructed
tube. It also permits any path inside the moving spot with each
coordinate changing by at most 1 mm per ns.

[PupilLight](PupilLight.antt) weights each infinitesimal beam
contribution by the fraction at its own location. It uses the
electron's flight time and both phosphor decay rates when counting
light emitted between the selected shutter edges at the glass.
[PupilFlux](PupilFlux.antt) proves the inequalities survive time
integration and addition of the two spectral bands. Every
[score position](PupilFrame.antt) is handled separately.
This calculation assumes the excited phosphor stays in place.
It doesn't model diffusion in the glass or a sensor shutter that
clips some rays in transit.

## What if I move the couch to the Moon?

In this model the brightness calculation alone has **no maximum
reading distance**. For the same 4 mm pupil and any $d\ge 3000$
mm, emitted light $N$ and admitted light $M$ satisfy

$$ 0.995 N \le \frac{d^2}{4}M \le N. $$

A common detector gain can absorb the distance. [PupilDetector](PupilDetector.antt)
shows that a ±2.2% relative error in the admitted signal still
fits [the reader's tolerance](PHOTO.md), even with an unknown
common offset. [PupilRead](PupilRead.antt) constructs the very
same list of 320 integers at every distance, by increasing gain
in proportion to $d^2$. The reader gets neither the distance nor
the gain.

This assumes a separate measurement of each position with that
precision. It says nothing about whether any telescope can do it.
A real pupil also diffracts light. A real counter can receive zero
photons. Neither problem goes away when you turn up the gain.
The [photon experiment](PHOTONS.md) counts individual detections
and proves how long the score can remain invisible.

[PupilReport.checked](PupilReport.antt) attaches this experiment
to every qualifying score, with the original lane, finish and car.
The formal inputs and the [checks to run](README.md) for the
underlying screen theorem are unchanged.
