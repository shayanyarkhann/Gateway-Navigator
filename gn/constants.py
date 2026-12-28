"""Numbers that everything else shares. Lengths are in km and times in seconds unless a name says otherwise."""
GM_MOON=4902.800118
GM_EARTH=398600.435507
GM_SUN=132712440041.2794 # all three from JPL's DE440 (Park et al. 2021)
EARTH_MOON_MASS_RATIO=81.30056907699153 # the value inside DE421, needed to split its Earth-Moon centre into two bodies
FIELD_RADIUS=1738.0 # the radius the gravity coefficients are scaled to
MOON_RADIUS=1737.4
AU=149597870.7
DAY=86400.0
HOUR=3600.0
EPOCH_JD=2459580.5 # 2022-01-01 00:00 TDB. We count seconds from here, because full Julian dates only resolve about 0.04 ms.
TDB_MINUS_UTC=69.184 # no leap second has been added since 2017
ORBIT_DAYS=6.562353 # the ideal 9:2 orbit
CM_S=1e5 # km/s to cm/s
