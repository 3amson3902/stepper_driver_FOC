# Cycloidal Drive Design Notes

These notes unpack `lm.json` into a reader-friendly format for cycloidal drive geometry and its real-world adaptations.

## Core Invariants

- Ideal cycloidal geometry is kinematic only and not directly manufacturable.
- Final disk profiles must deviate from the ideal to fit pins, bearings, elasticity, and tolerances.
- Load distribution after elastic deformation matters more than geometric purity.
- Cycloidal drives behave as compliant multi-body systems, not rigid mechanisms.

## Geometry Rules

- Profiles derive from hypocycloid rolling geometry.
- Gear ratio comes from the frequency difference between pin count and disk lobe count: `disk_lobes = pin_count - 1`.
- Any point on the disk can be expressed as a sum of rotating vectors.
- Phase modulation terms arise from rolling without slip and must be computed geometrically.

## Pin Contact Rules

- Pins are physical cylinders or rollers, never geometric points.
- The cycloidal disk profile is the envelope of pin centers offset inward by the pin radius (Minkowski subtraction).
- Pin–disk contact follows Hertzian contact mechanics.
- Initial torque load concentrates on a small subset of pins due to tolerance stack-up.

## Bearing Rules

- Eccentric bearing clearance shifts the instantaneous center of rotation.
- The cycloid disk does not follow a perfect rolling path in real operation.
- Bearing stiffness influences load sharing more than tooth profile accuracy.

## Clearance Rules

- Clearance must exceed machining tolerance.
- Clearance should scale with expected elastic deflection under load.
- Insufficient clearance causes jamming and heat.
- Excessive clearance causes noise and impact loading.

## Output Interface Rules

- Output pin holes deform and ovalize under load.
- Misalignment across disk thickness must be assumed.
- Bushings, crowning, or split disks mitigate output errors.

## Manufacturing Rules

- Pure cycloidal curves are difficult to machine accurately.
- Polynomial, spline, or circular-arc approximations are acceptable substitutes.
- Manufacturability improvements usually outweigh minor geometric inaccuracies.

## Design Priority Order

1) Bearing selection
2) Load distribution after deformation
3) Clearance strategy
4) Profile relief and compliance
5) Ideal geometry fidelity

## System Summary

Cycloidal drive design is the controlled deviation from ideal cycloidal geometry to achieve uniform load sharing in a compliant, tolerance-limited system.

## Related Equations

- Cycloidal gear modelling equations from Shin & Kwon (2006): [equation.md](./equation.md)

## References

1. Bednarczyk S. (2013). "Cycloidal gear development focused on the transfer of efficiency of the machines." In: Idzikowski A.: *Efficiency of working machines and equipment in the industry*, Press WZ PCz, Czestochowa, 117-225.
2. Bednarczyk S. (2014). *Determination of the gear geometry of the of the cyclo gear*, Silesia University of Technology Scientific Notebooks, Gliwice, 29-39.
3. Blagojevic M., Kocic M., Marjanovic N., Stojanovic B., Dordevic Z., Ivanovic L., Marjanovic V. (2012). "Influence of the friction on the cycloidal speed reducer efficiency," *Journal of the Balkan Tribological Association*, 18(2), 217-227.
4. Chmurawa M. (2002). *Cyclo gear meshing with modification*, Silesia University of Technology Scientific Notebooks, Gliwice, No. 1547, 21-39.
5. Feng P. H., Litvin F. L. (1996). "Computerize design and generation of cycloidal gearing," *Mechanism and Machine Theory*, 31(7), 891-911.
6. Figliolini G., Stachel H., Angeles J. (2013). "On Martin Disteli’s spatial cycloidal gearing," *Mechanism and Machine Theory*, 60, 73-89.
7. Hong-Liu Y., Jin-Hua Y., Xin H., Ping S. (2013). "Study on teeth profile modification of cycloid reducer based on non-Hertz elastic contact analysis," *Mechanism Research Communications*, 48, 87-92.
8. Hwang Y.-W., Hsieh Ch.-F. (2007). "Determination of surface singularities of a cycloidal gear drive with inner meshing," *Mathematical and Computer Modelling*, 45, 340-354.
9. Kabaca T. (2013). "A model teaching for the cycloid curves by the use of dynamic software with multiple representations approach," *Academic Journals*, 6(3), 40-50.
10. Meng Y., Wu Ch., Ling L. (2007). "Mathematical modeling of the transmission performance of 2K-H pin cycloid planetary mechanism," *Mechanism and Machine Theory*, 42(7), 776-790.
11. Rutkowski A. (1986). *Machinery parts*, WSliP, Warsaw, 323-325.
12. Shin J., Know S. (2006). "On the lobe profile design in a cycloid reducer using instant velocity center," *Mechanism and Machine Theory*, 41(5), 487-616.
13. Siczek K., Warda B. (2008). "Using of cycloidal gear in car selfstarter," *Journal of KONES Powertrain and Transport*, 15(4), 509-516.
14. Sung L. M., Tsai Y.C. (1997). "A study on the mathematical models and contact ratios of extended cycloid and cycloid bevel gear sets," *Mechanism and Machine Theory*, 32(1), 39-50.
15. Wang W.-S., Fong Z.-H. (2008). "A dual face-hobbing method for the cycloidal crowning of spur gears," *Mechanism and Machine Theory*, 43(11), 1416-1430.
16. Yan H. S., Lai T. S. (2002). "Geometry design an elementary planetary gear train with cylindrical tooth-profiles," *Mechanism and Machine Theory*, 37(8), 683-686.
