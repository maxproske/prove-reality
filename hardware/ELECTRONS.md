# How many electrons draw the decimal point?

In one [example tube](BEAM.md), the answer for the original
signal is about **30, 57, 92 or 135 million** in the six selected
100 ns windows. It depends on the palette. The dot can also be
**darker** than its surroundings.

Take an equally large patch immediately to its left. Under the drive
and beam conditions below, **at least 35 million electron equivalents
and 71 nJ** separate the two patches, even with a different trim on
every sample of the [filtered signal](RASTER.md).
[BeamBudget.contrast](BeamBudget.antt) determines the direction
using the actual palette.

That is a difference between two parts of the same picture.
It doesn't measure the change in mains consumption when someone
unplugs the ball.

## The experiment

Let $z$ be the dimensionless terminal or receiver level at the
selected sample. Choose this test calibration for the 100 ns
around its centre.

| Quantity | Assumption |
| --- | --- |
| Control voltage above cutoff | $(z-52)/8$ volts, within 10 mV |
| Current at actual overdrive $v$ | $v^2/2$ microamps, within 0.5% |
| Delivery | The [gun, steering and spot bounds](BEAM.md) hold for each arriving ray. |

The voltage and current can vary independently within these bands
throughout the window. A power law is a useful model for a CRT.
The [Philips curves](https://frank.pocnet.net/other/Philips/elcoma/Philips_ElectronTubes_8_1977-05.pdf#page=182)
give final accelerator current for several grid settings, and
[Olson's measurements](https://thorolson.com/wp-content/uploads/2023/05/19950700-smpte95-behindgammasdisguise.pdf#page=8)
discuss how the exponent depends on the operating conditions.
The quadratic law and these tolerances are **chosen for this
experiment**. Neither source guarantees them. A physical set
would need a measured transfer curve from mixer to screen current.

[BeamCurrent](BeamCurrent.antt) integrates the current in real time.
Multiplying microamps by nanoseconds gives femtocoulombs. Divide by
the [elementary charge](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.330-2019.pdf#page=118)
of $0.0001602176634$ fC. This measures continuous charge in units
of electrons. It is a real number. Predicting an integer count in
one trial needs a statistical model.

[BeamDose](BeamDose.antt) integrates the kinetic power delivered
to the screen, labelling each ray by the time it left the gun.
Every ray arrives with the energy it had on leaving the accelerator.
With $Q$ in fC and the kinetic energy per electron $K$ in keV,
the incident energy is $QK$ pJ. No phosphor efficiency enters here.

## Six samples, two ways

[BeamMeter](BeamMeter.antt) checks that foreground in the ball cell
is exactly columns 3–4 on rows 5–7, counting from zero. The
comparison uses columns 1–2 on the same rows. Both patches stay
inside the ball cell.

The middle columns below are for the unfiltered signal at the centre
of the calibration bands, held steady. [BeamReport.price](BeamReport.antt)
checks intervals one electron equivalent and one pJ wide. The last
column allows every receiver trim and all the voltage and current
errors at once. Its endpoints are rounded outwards.

| Mixer level | Electron equivalents, nominal | Incident energy, nominal | Electron equivalents, with tolerances |
| ---: | ---: | ---: | ---: |
| 84 | 29,959,243–29,959,244 | 61.319–61.320 nJ | 22,692,628–40,427,455 |
| 96 | 56,641,694–56,641,695 | 115.932–115.933 nJ | 46,391,138–70,828,176 |
| 108 | 91,750,183–91,750,184 | 187.792–187.793 nJ | 75,479,802–109,697,065 |
| 120 | 135,284,709–135,284,710 | 276.897–276.898 nJ | 115,247,468–157,034,121 |
| 156 | 316,444,510–316,444,511 | 647.691–647.692 nJ | 279,123,741–349,854,293 |

The final row can occur only on the background. The closest
allowed pair is 84 and 108. The two intervals for those levels
remain disjoint even though the lightest 84 and darkest 108
can occur on different rows, with different filter settings.

## Where the game enters

[TubeLab.every](TubeLab.antt) starts from the joint CPU and board
equations, including [continuous charge sharing](CHARGE.md).
It applies any theorem about a recorded [plate](TubeReader.antt)
to both directions of the [crossing theorem](FinishPicture.antt).
The waveform, time, lane and CPU history are the same in the
physical and sampled conclusions.

[BeamReport.checked](BeamReport.antt) instantiates that result on
the constructed hardware histories. [BeamExposure](BeamExposure.antt)
supplies a simultaneous realization for all 320 positions from
the sample stream alone. The bounds also apply to **any** solution
meeting the drive and steering conditions. A blank row has no
recorded decimal point and gets no six-pixel claim.

The count covers just the specified subinterval of each pixel.
Extra beam current outside those windows, interception, scattering,
spill, light from earlier fields and the stochastic nature of emission
are separate questions.
