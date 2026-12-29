# Has September 1982 reached you yet?

I'd like to place one instantaneous phone call on December 29, 2026.

> Somewhere near Gamma Cephei, please. I need a favour. In about
> eight months some light from a television in Illinois might come
> past you. Could you get a picture of it? Start before the race
> and keep the tape running after the car stops.

**They watch in 2027.** If I can stay on the line, I'll hear
the result that year too. A recording sent straight back at the
speed of light gets here in **2072**. The telescope is **4,300 AU
across**, about 643 billion kilometres. The window at the other
end can be a metre wide.

## Where was the TV?

I found a two-page spread in the spring 1983 issue of *Activisions*.
[Page 4](https://atariage.com/magazines/magazine_page.php?CurrentPage=4&MagazineID=23)
has the name of the game. Follow the top row across to
[page 5](https://atariage.com/magazines/magazine_page.php?CurrentPage=5&MagazineID=23).
There's 5.51, three names, and **Todd Rogers, Bridgeview, IL**.

[A profile of Rogers](https://www.cltampa.com/news/game-boy-12215213/)
puts him there growing up, working on Dragster in suburban Chicago
from 1980 to 1982. [He said he sent Activision a photograph](https://kotaku.com/doubt-and-drama-still-haunt-an-old-seemingly-impossibl-1796714894).
The [record was subsequently withdrawn](https://kotaku.com/guinness-officially-nixes-todd-rogers-dragster-records-1822568394).
The newsletter tells us what Activision printed. It can't tell us
what the TV showed.

My best guess is a TV at home. Use the [USGS point for the
village](https://edits.nationalmap.gov/apps/gaz-domestic/public/search/names/2397453),
41.7403° N, 87.8066° W, to work out the sky. The observers will
have to search the town. We have no address for the experiment,
time of day, screen dimensions or evidence of an open window.

## Where do I put the telescope?

[NASA puts the star Gamma Cephei and its planet Tadmor](https://science.nasa.gov/universe/exoplanets/the-planet-that-wasnt-there-oh-wait-it-was/)
about 45 light years away. Pick a point **exactly 45 light years
from the TV at emission**, six arcminutes south of the star's
[catalogue direction](https://pure.au.dk/ws/files/428995730/ek_thesis.pdf#page=158)
in the J2000 coordinate system. That's about 4,967 AU off the
star's sight line. The telescope's radius is 2,150 AU.

| Which way to look | Right ascension | Declination |
| --- | ---: | ---: |
| From the 1982 TV to the centre of the telescope | 23h 39m 20.59s | +77° 31′ 59.25″ |
| From the telescope back along that ray | 11h 39m 20.59s | −77° 31′ 59.25″ |

That's a meeting point in space. The star is a landmark. Its
published distance of 13.78 ± 0.03 parsecs gives about 44.94
light years. At that distance the best guess for the listed
race would move into August 2027, with about **36 days** of
uncertainty from the distance alone.

Find Earth **where it was when the light left**. Track the disk,
the rotation of Illinois into view and the patch containing the
TV. Capture enough surrounding detail to identify the set and the
lane. The coordinates specify the central ray in an ideal fixed
frame. Acquiring a particular window and following it to a fraction
of a millimetre are still jobs for our friends.

## What year do I book?

[The date attached to the record](https://community.element14.com/challenges-projects/element14-presents/benheck/ben-heck-exclusive/w/documents/3234/atari-dragster-speed-test-record---man-vs-computer)
is September 1, 1982. It's the best day to try first. I couldn't
verify that it was the day he played. Chicago was on
[daylight time](https://www.timeanddate.com/time/zone/usa/chicago?year=1982),
five hours behind UTC. Add [45 Julian years](https://www.nist.gov/pml/time-and-frequency-division/popular-links/time-frequency-z/time-and-frequency-z-x-z),
or 16,436 days and six hours, to each end of that local day.

| If Todd played… | Record at the centre of the telescope, approximately in UTC |
| --- | --- |
| Any time that day | September 1, 2027 at 11:00 through September 2 at 11:00 |
| At 8 pm that day, for example | September 2, 2027 at 07:00 |
| Any time in 1982 | January 1, 2027 at noon through January 1, 2028 at noon |

Start early and finish late. These dates use a fixed distance and
86,400-second days. Allow for motion, clock conventions, range
error and the time for the wavefront to reach the whole aperture.
An ordinary request sent from Earth in 2026 would arrive around
2071. [We can't chase the light](OldLight.antt). Even the instant
call only helps if somebody is already out there.

**What if it was earlier?** At 45 light years the chance to watch
most of 1980 and 1981 has passed. To catch all of 1982 our friends
would have about three days to get ready.
Move three light years farther along the same ray. Book January 2028
through December 2030, with margin at both ends, to catch all three
years. The same angular size now costs **4,587 AU**. Each extra
day of notice adds about **39 million km** to the diameter. That's
a scaling estimate. The checked design below is for 45 light years.

## Will the light get out of the room?

I chose a star so far north that it never sets in Bridgeview.
As Earth turns, the centre of the telescope stays between about
29° and 54° above the horizon, within 17° of true north.
At 8 pm in the example it is 41° up, 17° east of north. A ray
from the centre of the TV reaches a wall a metre away **30 cm to
the right facing north and 92 cm up**.

Try an upright TV facing north. In that wall put an open window
centred horizontally on the tube, with its sill 40 cm above the
centre of the glass and the top 155 cm above it. Make it a metre
wide. [Every ray](BridgeWindow.antt) from the 20 cm square
containing the score to the entire disk fits through the opening
at **every hour**. Nobody needs to move the TV for the shot.

This is one possible room. A wall, a curtain, a person or the roof
next door could have intercepted those rays. No diameter recovers
a direct image through an opaque wall.

## Why so big?

Take the top of the decimal point and the background just above
it. On the [model TV](BeamWindow.antt) their centres are 0.8 mm
apart. Looking down on an upright screen squeezes the gap.

| View | Apparent spacing at the TV | Diameter at 565 nm |
| --- | ---: | ---: |
| Straight at the glass | 0.800 mm | 2,451 AU |
| Lowest in the sky | 0.698 mm | 2,808 AU |
| 8 pm example | 0.601 mm | 3,261 AU |
| Highest in the sky | 0.467 mm | 4,201 AU |

These are rounded [Rayleigh thresholds](DIFFRACTION.md) for an
ideal filled circular aperture. [BridgeLens](BridgeLens.antt)
gives a little room for uncertainty. **4,180 AU can miss that
pair** near the highest view. **4,300 AU passes every distinct
pair** of the 320 nominal positions all day. Blue light at 440 nm
would need only 3,321 AU for that test. I kept the larger design
for the light budget. Two small telescopes 4,300 AU apart wouldn't
collect the light of the disk.

There is a slight problem with pressing Record. The same flash
reaches the centre **405.27 seconds before it reaches the rim**,
rounded to a hundredth of a second. The array needs to compensate
for the curved wavefront and combine the light with the right
phase. Simply adding the recordings would mix different races.
Even a signal from the centre to the edge takes 12.42 days.
[Starting with 247 days or less](BridgeDelay.antt), a crew
spreading out from the centre would need at least 5% of light
speed just to get to the rim on time.

## What would we actually see?

I tried the [optical model](replay/BRIDGE.md) on the
[transistor replay](replay/README.md) at the steepest angle.
The model follows the beam as it moves, lets the light from each
position blur into its neighbours, then reads the result with
the cartridge's own font. At the expected light levels it gets
**5.51** on picture 505. The car is 408 units short of the line.

| Picture | What the telescope reads | Where the car is |
| --- | ---: | --- |
| 505 | 5.51 | Racing, 24,424 |
| 506 | 5.54 | Racing, 24,677 |
| 508 to 700 | **5.57** | Finished, 24,929 |

On the [separate one-bit experiment](HUMAN.md) it reads **5.51**
after the car has stopped exactly on the line, through 120 complete
redraws. The same controls without the upset give **14.66**. The
telescope preserves the difference.

**Ask for the whole race and the next two seconds.** One perfect
picture of the digits can be [identical before and after a
finish](TWINS.md). Preserve the lane, the indicator and the order
of the pictures. Only combine repeated exposures after establishing
that the car has finished and the score has settled. A recording
can't inspect the RAM or certify the whole history of the machine.

We have a place to look and a size for the instrument. We don't
know whether those photons ever left the room. And if the original
Atari behaved as in the [intact proof](../PROOF.md), our friends
can spend the next 45 years sending us a very nice picture of
**5.57 or slower**.

[Check the geometry, photon counts and seven replays](replay/BRIDGE.md) ·
[Proof ledger](LEDGER.md) · [Back to Cool Things](../COOL_THINGS.md#can-i-call-someone-who-hasnt-seen-1982-yet)
