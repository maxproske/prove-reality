# The worst place in the solar system to watch Dragster

I put the couch on the Moon and pointed a **4 mm pupil** at a TV
back on Earth. There are no clouds. The Moon never sets. The TV
stays on for a year. The receiver knows the location of every
score pixel and gets a separate photon count for each one, even
from that distance.

**There's at least a 95% chance that it collects zero photons from
the score all year.** Give it two equally likely candidate videos
and let it use any algorithm on those counts. Its error rate is
at least 47.5%. Flipping a coin gets 50%.

This is a bound for the [model tube](LIGHT.md) and the [diffuse
screen and aperture](PUPIL.md). The calculation assumes whole
detections with means given by the admitted photon equivalents
times a detection efficiency between zero and one. It allows
arbitrary correlations. A brighter TV, a telescope, or information
from outside the score could change the result.

## Why a year?

Use the [average Earth–Moon distance](https://science.nasa.gov/moon/facts/)
as a round example, 384,400 km. Keep that separation fixed. Look
only at the 40 by 8 score patch. Count 60 complete scans per second
for 365 days. That's **605,491,200,000** separate measurements.

[PhotonBand](PhotonBand.antt) bounds the light in each position.
Even the brightest permitted paper delivers at most 1,350 photon
equivalents at the couch. For distance $d\ge 3000$ in millimetres,
a common upper bound on each mean is

$$ b = \frac{1350 \cdot 3000^2}{d^2}. $$

With $n$ measurements the expected total is at most $nb$.
At the Moon that's less than 0.05 for the entire year. Any
nonempty record costs at least one photon. So the chance of an
empty record is at least $1-nb$.

| Distance | Exposure | Lower bound on a blank record | Lower bound on error |
| --- | --- | ---: | ---: |
| 20 km | One scan | 99.028% | 49.514% |
| 384,400 km | One scan | 1 − 2.64 × 10⁻¹¹ | (1 − 2.64 × 10⁻¹¹) / 2 |
| 384,400 km | One year | 95% | 47.5% |

The digit can change. So can the palette, the receiver settings,
the beam and the efficiency. Each scan must obey the brightness
cap. The observer gets the complete list of counts. The theorem
gives it no information about *when* within a measurement a photon
arrived, or about other parts of the TV. The counts are of signal
photons only.

[PhotonFilm](PhotonFilm.antt) serializes the 320 positions of
each scan in raster order. [PhotonNoise](PhotonNoise.antt) and
[PhotonJoint](PhotonJoint.antt) allow any discrete joint law
with the specified means. Finite vectors of natural counts have
only countably many possible outcomes. A reader assigns a real
probability in $[0,1]$ to answering B for each possible list. If
it answers B with probability $p$ on a blank record, the two
conditional error probabilities are at least $p(1-nb)$ and
$(1-p)(1-nb)$. This proves the last column for equal priors.

**Can the bound on darkness be improved using just the means?**
[PhotonSharp](PhotonSharp.antt) constructs a law that attains it
for the actual sum of the means, whenever that sum is at most one.
Let exactly one photon land at position $i$ with probability
$\mu_i$, its prescribed mean. Give the remaining probability to
complete darkness. [PhotonRain](PhotonRain.antt) checks the mass
and each moment. This is a mathematical control. Real phosphor
doesn't have to arrange its emissions this way.

## Back on the couch

For a more useful detector I used a stronger physical assumption,
the [Poisson model for photon shot noise](https://gfxcourses.stanford.edu/cs348k/spring26content/media/camera1/02_camerapipeline.pdf#page=14).
I know the last character is either a 7 or a 1. I know whether
ink is brighter than paper. I don't know the palette, receiver
settings or level of any one spot.

* Collect the light from the **nine** positions occupied by ink
  in a seven and paper in a one in a counter $X$.
* Collect the light from the **twelve** positions that change the
  other way in a second counter $Y$.
* Compare $4X$ with $3Y$. This compares photons per position.
  If $4X>3Y$, the first set is brighter. Otherwise choose the
  second set. Use the known polarity to decide which one has ink.

The [font check](GLYPHS.md) supplies both mask sizes.
[PhotonBuckets](PhotonBuckets.antt) sums the admitted light in
those exact masks. The counters are independent Poisson variables
with means equal to those sums times a common efficiency $\eta$.
This assumes the instrument can route the spots separately. It
ignores optical blur, dark current, saturation and background light.

| Distance | Efficiency | Upper bound on error per digit, one scan |
| --- | ---: | ---: |
| 3 m | 100% | 10⁻⁸⁰ |
| 3 m | 10% | 10⁻⁸ |
| 10 m | 100% | 10⁻⁷ |
| 15 m | 100% | 10⁻³ |

At **4 km** even an ideal reader using these two counts alone has
at least **49.5%** average error with equal priors. That's a
different experiment from giving it the full film.

## Where the numbers come from

At the couch, before multiplying by efficiency, the proved ranges
in photon equivalents per position are as follows. They include
the beam, receiver and phosphor tolerances.

| Mixer level | Lower | Upper |
| ---: | ---: | ---: |
| 84 | 86 | 156 |
| 96 | 176 | 273 |
| 108 | 286 | 423 |
| 120 | 437 | 606 |
| 156 | 1,059 | 1,350 |

Use these ranges at greater distances by multiplying both ends by
$(3000/d)^2$. [The five palettes](TubeGrid.antt) never pair 96
with 108. The two worst admissible pairs of dim upper bound and
bright lower bound are $(156,286)$ and $(273,437)$.
Using the brightest dim and dimmest bright independently would
throw away most of the separation.

For means $x,y$ the exact probability generating function is

$$ E[r^X s^Y]=\exp(x(r-1)+y(s-1)). $$

[PhotonLaw](PhotonLaw.antt) proves normalization and this moment
for one counter using the exponential series. [PhotonMean](PhotonMean.antt)
and [PhotonPair](PhotonPair.antt) construct expectations and
prove the two-counter inequality. The sums run to infinity.

Suppose the first set is brighter. On an error, including a tie,
$(14/13)^{3Y-4X}\ge1$. Its expectation bounds the probability
of error. Substitute $r=(13/14)^4$ and $s=(14/13)^3$. Reverse
the signs when the other set is brighter. [PhotonRate](PhotonRate.antt)
checks the four worst cases by rational inequalities. Either
conditional error probability is bounded by

$$ \exp\!\left(-193\eta(3000/d)^2\right). $$

[PhotonDecimal](PhotonDecimal.antt) proves $\exp(12/5)\ge10$
using $(1+3/40)^{32}$. [PhotonDistance](PhotonDistance.antt)
therefore certifies error at most $10^{-k}$ whenever
$k d^2\le723750000\eta$. The same module bounds the sum of the
two means by $158436000000\eta/d^2$ using the paired palettes.
[PhotonVote](PhotonVote.antt) includes both polarities and the
tie rule.

For the independent model, [PhotonExact](PhotonExact.antt)
also proves the probability of a blank record is exactly
$\exp(-\sum_i\mu_i)$ for any finite number of positions. It
checks a fair coin has error exactly one half. [PhotonSky](PhotonSky.antt)
collects the independent and correlated results.

## What has to be on the TV?

[PhotonReport.checked](PhotonReport.antt) works downstream of the
same finish, selected lane and shutter exposure as [the optical
experiment](PUPIL.md). For the two-counter test it additionally
uses the lettering certificate from the supplied cartridge.
[PhotonSource](PhotonSource.antt) takes the actual last cell if
the displayed time ends in either digit. It also makes both
test patterns from a sample of the decimal point and a sample
of its background. Those alternatives work for every qualifying
score. A comparison between a 7 and a 1 doesn't require a race
that finishes in 5.51.

These are guarantees about the stated light and count models.
They don't measure a human visual threshold or a particular CRT.
At the couch the most unrealistic feature may be the ability
to keep the light from neighbouring positions apart. The
[diffraction calculation](DIFFRACTION.md) puts that assumption
to a separate test.
