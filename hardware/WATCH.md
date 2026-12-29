# How fast do I have to drive past the Atari?

**43,884,486 m/s**, to the nearest metre per second. That's about
14.64% of the speed of light. Keep it up for 5.57 seconds in
the living room and your watch advances 5.51 seconds. You've
gone 244,437 km.

If you start and stop your watch when you **see** two flashes,
you can get away with **3,246,755 m/s**. Drive straight towards
the TV. The second flash has less distance to cover.

Both are speed limits in the mathematical sense. Rattle checks
that the named speed suffices in each experiment and that a lower
speed cap fails, even if you can steer and accelerate at will.

## Three pairs of events

One stationary TV emits two pulses 5.57 seconds apart. Write $T$
for that interval and $W$ for 5.51 seconds. Use synchronized clocks
in the room, flat spacetime and the [SI speed of light](https://www.bipm.org/en/si-base-units/metre).
Distances below are in light seconds and $v$ is speed divided by $c$.

### 1. What does my watch say?

Start and stop the watch at the two **room times**, wherever you
happen to be. [WatchPath](WatchPath.antt) describes an ideal clock
on a smooth three-dimensional path. Its nonnegative rate satisfies
the [proper time equation](https://math.ucr.edu/home/baez/physics/Relativity/SR/TwinParadox/twin_spacetime.html).

$$
\dot\tau^2 + \dot x^2 + \dot y^2 + \dot z^2 = 1.
$$

A speed cap $v$ makes the watch advance at least
$T\sqrt{1-v^2}$. The [smallest feasible cap](WatchLimit.antt)
is $\sqrt{1-(W/T)^2}$. Cruising attains it. So can a change
of direction at constant speed. If you attain the bound, the
elapsed time has to be exactly proportional on **every prefix**
of the journey. You can't save by dawdling first.

### 2. What times do I assign to the two events at the TV?

Two different positions in your moving coordinate system.
[WatchBoost](WatchBoost.antt) checks the [Lorentz transformation](https://iep.utm.edu/proper-t/),
its inverse, the interval and the direction of causal signals.
At the speed above, the emissions are $T^2/W$, about **5.630653
seconds**, apart in your coordinates. [WatchRace](WatchRace.antt)
checks this and the wristwatch answer side by side.

### 3. What if I click when I see the flashes?

Let $b$ be the time between **receptions** on the room clocks.
If your distances at reception are $r$ and $s$, then $b=T+s-r$.
[WatchLight](WatchLight.antt) proves the two-sided
[Doppler bound](https://sites.science.oregonstate.edu/coursewikis/GSR/book/gsr/doppler.html)
for the elapsed watch time $w$.

$$
(1-v)T^2 \le (1+v)w^2,\qquad
(1-v)w^2 \le (1+v)T^2.
$$

The calculation only needs the speed cap and actual endpoints.
[WatchCone](WatchCone.antt) proves that displacement squared
plus elapsed proper time squared is at most $b^2$, including
for a bent route. [WatchApproach](WatchApproach.antt) constructs
a straight approach that attains the lower endpoint at
$v=(T^2-W^2)/(T^2+W^2)$. You close about 17,891 km between
receptions. If you try the faster speed from the first question
head-on, [the result](WatchSignal.antt) is about **4.806422 s**.

Can the faster speed give 5.51 both ways? [Yes](WatchFlyby.antt).
Pass at any perpendicular distance, arranging for closest approach
halfway between the two **receptions**. For a straight pass at that
speed this centring is necessary. Even if you brush the TV, you're
at least 122,218 km away when each flash catches you.

## Which 5.57?

The game counts turns. Its stored time, its displayed time and
the time between two physical events needn't agree. The table
treats each interval in turn as the duration on the room clocks.
Each speed lies between the listed integer and the next m/s.

| Room interval | Seconds | Watch on room schedule | Watch triggered by light |
| --- | ---: | ---: | ---: |
| Displayed number | 5.57 | 43,884,485 | 3,246,754 |
| Stored game time | 5.5778 | 46,601,007 | 3,666,222 |
| Countdown expires to crossing | 5.540539 | 31,432,973 | 1,656,967 |
| First nonzero speed to crossing | 5.507008 | Already under | Already under |
| First distance change to crossing | 5.473727 | Already under | Already under |
| 331 complete gaps, nominal lower bound | 5.523778 | 21,161,506 | 748,730 |
| Same bound, CPU 0.25% fast | 5.51000343 | 334,484 | 186 |

The write times and stored digits come from the [timed replay](../RIOT.md#a-timed-run).
[WatchTiming.run](WatchTiming.antt) uses that execution's marks
directly. The last two rows use [WatchFloor](WatchFloor.antt)
and the [minimum loop gap](../RIOT.md#minimum-time-between-pictures).
They describe a lower bound between loop boundaries. No claim
of a real oscillator tolerance or an attainable race at that
limit follows. The table targets **exactly** 5.51 without rounding
a watch display.

## Can you watch it backwards?

For the [model tube](BEAM.md), pick any two different samples in
scan order from the 320 positions. Pick any electron from each
100 ns gate and any allowed point in each spot. Even allowing
for the flight times, the second impact is at least 178.18 ns
later in the room. Light can get between the two spots in under
a nanosecond.

[WatchGlass](WatchGlass.antt) and [WatchOrder](WatchOrder.antt)
prove that every inertial frame still separates the impacts
by at least **178 ns**, in the same order. Send a direct flash
at each impact. Even a moving receiver that intercepts both
must intercept the second at least **88.59 ns** later on the
room clocks. Its only constraint is that it can't travel faster
than light between receptions. The proof doesn't assume which
reception comes first.

[WatchReport](WatchReport.antt) applies the result to both
receiver paths on the qualifying score. This is an order theorem
for impacts and prompt signals. [Afterglow](LIGHT.md) can overlap.
Resolution, the colour shift and the ability to see anything
at all from a moving vehicle are separate problems.

## A genuine 5.51 after the finish

The timed run actually draws 5.51 while the car is still racing.
[Here's when that news gets to you](ECHO.md).

To meet the stationary clock twice without firing an engine
on the driver's watch, [put the Atari near a black hole](BLACKHOLE.md).
