# Find the burn

**Real data, one hidden engine burn, and nothing but a spreadsheet.** About 40 minutes. For anyone who knows Pythagoras and what velocity is.

On 21 December 2022, a 25 kg spacecraft called CAPSTONE was falling towards the Moon from about 65,000 km away. At some point that morning its engine fired for a short time. NASA's Jet Propulsion Laboratory (JPL) published the path, but not the burn. Can you find it?

## The data

The velocity of CAPSTONE relative to the Moon, in metres per second, along three fixed directions. Times are in JPL's time scale, TDB.

| Time | vx | vy | vz |
| --- | ---: | ---: | ---: |
| 06:00 | −36.549 | −34.824 | 140.023 |
| 07:00 | −35.469 | −38.118 | 144.647 |
| 08:00 | −34.330 | −41.433 | 149.309 |
| 09:00 | −33.129 | −44.770 | 154.012 |
| 10:00 | −31.864 | −48.127 | 158.760 |
| 11:00 | −30.422 | −50.884 | 163.593 |
| 12:00 | −29.022 | −54.286 | 168.441 |
| 13:00 | −27.550 | −57.712 | 173.343 |
| 14:00 | −26.003 | −61.161 | 178.305 |

## Your turn

1. Is the spacecraft speeding up or slowing down? Work out its total speed at 06:00 and at 14:00. Why does this make sense for something falling towards the Moon?
2. For each hour, work out how much vx, vy and vz changed. You should get eight rows of three numbers.
3. Look down each column. Gravity changes slowly, so the numbers should drift smoothly. In one hour, they don't. Which one?
4. What *should* the changes have been in that hour? Make a good guess from the hours just before and just after.
5. Subtract your guess from the real change. You now have the three parts of the engine's push.
6. Combine them with Pythagoras in three dimensions: √(x² + y² + z²). How big was the push?

## Check yourself

<details>
<summary>Answers</summary>

1. About 149 m/s at 06:00 and 190 m/s at 14:00. It speeds up because the pull of gravity points mostly along its motion.
2. The hours around the burn:

| Hour | Change in vx | Change in vy | Change in vz |
| --- | ---: | ---: | ---: |
| 08:00 to 09:00 | +1.201 | −3.337 | +4.703 |
| 09:00 to 10:00 | +1.265 | −3.357 | +4.748 |
| **10:00 to 11:00** | **+1.442** | **−2.757** | **+4.833** |
| 11:00 to 12:00 | +1.400 | −3.402 | +4.848 |
| 12:00 to 13:00 | +1.472 | −3.426 | +4.902 |

3. 10:00 to 11:00. The change in vy is −2.757, while its neighbours are close to −3.4.
4. The average of the hours before and after: +1.3325, −3.3795 and +4.798.
5. About +0.11, +0.62 and +0.035 m/s.
6. **0.63 m/s**, a slow walking pace.

The operators published their own figure for this burn, which they call OMM-5: they planned 0.619 m/s and later worked out that it had been 0.634 m/s.
</details>

## Going further

- The spacecraft had a mass of about 25 kg at launch. How much momentum did the engine give it? If the push lasted two minutes, what was the average force?
- Why does averaging the two neighbours work so well here? Would it work as well just before the closest approach to the Moon, where gravity changes quickly?
- The code in this repository does the same thing with a full gravity model, for every hour of the mission. It finds this burn at 10:08 in the table's time scale, which is 10:07 UTC. Could you have worked out the minute from the table? What extra data would you need?

*Data: JPL Horizons, target −1176, centre 500@301, ICRF axes. Operators' figures: [SmallSat 2024](https://digitalcommons.usu.edu/cgi/viewcontent.cgi?article=5873&context=smallsat), Table 5.*
