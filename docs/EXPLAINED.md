# The project, step by step

For readers who know some school physics but no orbit mechanics. [METHOD.md](METHOD.md) has the equations.

## 1. The orbit

Picture a stretched loop around the Moon that passes over both poles. On one side it dives to about 3,300 km from the Moon's centre. On the other it swings out to about 71,000 km. One lap takes six and a half days.

NASA picked this orbit for Gateway, its planned lunar space station. It keeps the Earth in view, and nine laps take almost exactly as long as two lunar months. That means a spacecraft that keeps to the timetable also keeps out of the Earth's shadow. NASA paused the station in March 2026. By then one small spacecraft, CAPSTONE, had been flying the orbit since November 2022.

## 2. The catch

The orbit is slightly unstable. Think of a pencil balanced on its tip, falling very slowly. A small error roughly doubles every lap, so after ten laps it is more than a thousand times bigger, and the spacecraft drifts away from the Moon.

So the operators nudge it with its engine every few weeks. These nudges are small, usually slower than walking pace.

A nudge can do two different jobs:

- **Hold the orbit.** Cancel the growing error before it wins.
- **Keep the schedule.** Arrive at the next close passes at the right time, so the shadow is avoided.

This project asks what each job cost.

## 3. The missing list

JPL publishes where CAPSTONE was at every moment. It doesn't publish when the engine fired. The operators have written papers with averages and a few examples, but no public list of the burns turned up in a search for one.

The burns are hidden in the path, though. An engine changes a spacecraft's velocity in minutes. Gravity never does that.

## 4. Finding a burn

Imagine filming a thrown ball and covering part of the film. If you know gravity, you can work out where the ball should be when it comes back into view. If it isn't there, something else pushed it.

The code does this for every hour of the mission:

1. Take the position and velocity at the start of the hour.
2. Work out where gravity and sunlight would carry the spacecraft in one hour.
3. Compare that with the published position and velocity.

In a normal hour the difference is tiny: about 3 cm, and one or two hundredths of a millimetre per second. During a burn it is thousands of times larger.

To measure a burn, the code flies the path before it forward and the path after it backward. The two paths cross at the moment of the burn. The difference in velocity at the crossing is what the engine did.

You can try this yourself with real numbers and a spreadsheet: [Find the burn](WORKSHEET.md).

## 5. Telling burns from seams

JPL's record was stitched together from 140 navigation files. Where two files meet, the path jumps a little, because the two estimates disagree. A seam can look like a burn.

There is a simple difference. An engine changes velocity, but it can't move a spacecraft from one place to another in an instant. So if the two paths really cross, it was a burn. If they pass by each other without meeting, it was a seam.

## 6. Working out what a burn was for

The operators have published their rule. They pick the smallest burn that fixes two things at a close pass six and a half laps later: how fast the spacecraft moves along the Earth–Moon line, and when it gets there.

The code can check this. It nudges the spacecraft a tiny bit in each direction, flies it ahead, and sees how the speed and the arrival time change. That gives two arrows: the best direction for changing the speed, and the best direction for changing the time.

The smallest burn that fixes both has to lie flat in the sheet that contains the two arrows. A burn in a random direction would usually stick out of that sheet by 30° or so. The four burns used to build the method stick out by less than 0.3°.

## 7. Splitting the bill

Take one real burn, OMM-13 in February 2023:

- The whole burn was 18.7 cm/s.
- Fixing the speed alone would have cost 5.1 cm/s. This is the price of holding the orbit.
- Fixing the arrival time as well added the other 13.6 cm/s. This is the price of the schedule.

Do that for every burn, add everything up, and you have the bill for the whole mission.

**One warning.** The two arrows point almost the same way, about 10° apart. The reason is that one growing error spoils both the speed and the arrival time. So a single push often does both jobs, and the bill depends on which job you charge first. This project charges the orbit first, because without the orbit there is no schedule to keep. The results also show the sum done the other way round.

## 8. Rules first, answers second

It is easy to fool yourself by adjusting a method until the answer looks nice. So the rules, limits and predictions were written down in [PROTOCOL.md](../PROTOCOL.md) before the full record was opened. The Git history shows the dates.

## 9. Hard questions

**Didn't the operators already know all this?**
They know their own burns, and they wrote the rule. The theory belongs to them and to the researchers cited in [METHOD.md](METHOD.md). What this project adds is a public record of the burns that anyone can check, an independent test of the rule, and the split of the bill.

**Is this the fuel the spacecraft used?**
No. It is Δv, the change in velocity. Turning that into fuel needs the mass at each burn, the engine's efficiency, and the losses from a thruster valve that got stuck open. Those aren't public burn by burn.

**Are these measurements of what the engine did?**
Not always. JPL's record is the navigation team's best estimate, and some of its burns are the plan rather than the outcome. For the four known burns, one matches the outcome and three match the plan. The biggest difference between the two is 13%.

**Why trust the gravity model?**
Because it explains the quiet hours. Outside burns and seams, almost nothing is left over, even at the closest pass, where the Moon's uneven gravity matters most.

**The method was built on four burns. Isn't that circular?**
Yes, for those four. That is why they don't count in the test of the rule. The other burns do.

**Would the mission really have cost that much less without a schedule?**
Not exactly. The split looks at one burn at a time. Without a schedule, the earlier burns would have been different too, and so would the errors they left behind.

**Why ignore burns under 4 cm/s?**
The operators don't plan maintenance burns under 5 cm/s. The spacecraft also fires its thrusters briefly to slow down its spinning wheels, and each of those adds about 1 cm/s. The limit keeps the two apart. The smaller events are still listed.

**Who wrote the code?**
Claude, an AI assistant made by Anthropic, working for Shayan. Shayan started the project and directs it. The question came out of a review of the first version, and he approved it.

## 10. Words

| Word | Meaning |
| --- | --- |
| Δv | "Delta-v", a change in velocity. The usual price tag for a burn |
| Burn | A short firing of the engine |
| OMM | Orbit maintenance maneuver, the operators' name for a station-keeping burn |
| Perilune | The closest point to the Moon |
| NRHO | Near-rectilinear halo orbit, the family this orbit belongs to |
| Horizons | JPL's public service for the positions of planets and spacecraft |
| TDB, UTC | Two ways of keeping time. TDB was 69.184 seconds ahead of UTC during this mission |
