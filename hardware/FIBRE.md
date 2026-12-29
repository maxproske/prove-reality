# Where do the three spare lights go?

Keep the **5.5778** finish. The TV puts up 5.57 and keeps putting it
up. The last digit has twenty dark positions. A one has twenty-three.

[Erase nine strokes and add twelve](GLYPHS.md). On this TV the ink
is dark, so twelve bright spots need to go dark and nine dark spots
need to light up. That leaves three bright spots' worth of light.
If you want to keep every photon in the picture, where do you hide it?

**In the ink.** A dark stroke can get a little brighter and still
count as dark. The trick is finding enough of them.

## Three fixed pieces of glass

These are idealized light paths on a registered image of the tube.
They can stay in place for the entire race. They have no trigger,
score sensor or power supply. They do need precise alignment.

| Sites routed | Ink decisions changed | What happens to the excess | Direct exposure |
| ---: | ---: | --- | --- |
| 21 | 21 | Lose 5/48 of the light from the twelve donors | Whole brightness range |
| 30 | 21 | Keep everything | Nominal levels |
| 31 | 21 | Keep everything | Whole brightness range |

[Build the layout from the cartridge](FibreSites.antt). Use two
mixing chambers. The twelve bright positions that have to go dark
are the donors. Call their average brightness A.

* Give the nine newly bright positions A each. This takes three
  quarters of the incoming donor light.
* Take the light from the nine old strokes that are being erased.
  Add the light from any old strokes routed through the second chamber.
  Mix in another 1.75 A from the donors for the 21-site version,
  or all the remaining 3 A for either larger version.
* Divide that pool equally among the twelve new ink positions and
  the old strokes routed through the chamber. There are eleven
  positions dark in both glyphs. The small device leaves all eleven
  untouched. The larger ones leave just two or one untouched, starting
  at column 3 of row 0 in the last digit. Count from zero.

[FibreRoute](FibreRoute.antt) balances the light for arbitrary inputs.
The [reading proof](FibreRead.antt) uses the direct bright-paper
exposure. Each dark input may vary independently from 255 to 262
million equivalent photons, each bright one from 2,697 to 2,764
million. The decimal point and the other three cells stay put.
The [fixed reader](LIGHT.md) allows a different threshold anywhere
from 614 to 646 million at each position. The [camera](PHOTO.md)
gets its own calibration and up to 2.7% error including rounding.

## Could a cleverer route use fewer sites?

Let N count every position the device edits, including ones that
stay ink. Allow arbitrary redistribution anywhere among the 320
positions, even in the decimal point. Nobody can end brighter than
the original paper level b. The two input levels are b and d. Ask
for the right answer even at the lowest threshold t.

There are three more dark strokes overall. The added light must fit
under the ink threshold. Nine of the edited positions already have
to end bright. [FibreLower.bound](FibreLower.antt) gives

    total out + 3 (b − d) ≤ total in + (N − 9) (t − d).

Use b = 2,730,617,500, d = 258,520,000 and t = 614,000,000.
Editing just 21 positions forces a loss of at least **3,150,532,500**
equivalent photons. Keeping everything takes **at least 30**.
Raise the two input levels together by 1% and the minimum is **31**.
Both sets of levels fit the paper and ink bounds. These are lower
bounds for that class of inputs and that brightness cap. Membership
in the bounds alone does not establish that a given tube produces
either exact exposure.

[FibreMatch](FibreMatch.antt) supplies matching constructions.
[FibreReport.checked](FibreReport.antt) applies the three devices
to the existing proof of a recorded 5.5778. The 30-site guarantee
requires nominal levels in the last cell. The other two tolerate the
full range. Each repeat of the finished plate is a separate exposure.

The [independent replay](replay/settled.py) checks the original
stopped car over pictures 508 through 700. On the identical strips
it runs each layout, checks the sum, peak and footprint, and submits
the entire plate to the reader. At 1% more light the 30-site layout
really does fail at the low threshold. See the [replay command](GLYPHS.md#did-the-car-actually-finish).

A site is a sampled region of the image. The number of individual
phosphor grains inside one is unknown. No glass was built, and no
grain was modified. A real device would still have to meet the
light budget, acceptance angles, registration and blur limits.
For a much simpler layout, [let Todd take 75 seconds](GLARE.md#one-piece-of-glass).
