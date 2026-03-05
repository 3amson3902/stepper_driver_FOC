# Cycloidal Gear Modelling (Shin & Kwon, 2006)

Modelling a cycloidal gear is possible with the equations presented by Shin and Kwon (2006):

Position of a cycloid point B (cartesian components):

```
Bx = r·cos(φ) − q·cos(φ + Ψ) − e·cos(Nφ)
By = −r·sin(φ) + q·sin(φ + Ψ) + e·sin(Nφ)
```

Where:

- `r`: distance between the ring gear rollers [mm]
- `q`: radius of the ring gear roller [mm]
- `N`: number of rollers of the ring gear
- `e`: eccentricity value [mm]
- `Ψ`: contact angle between the roller and the lobe of the cycloid gear [°]
- `φ`: angle between point B and the x-axis in the central point of the coordinate system [°]

Contact angle between roller and lobe (valid for 0° ≤ φ ≤ 360°):

```
Ψ = atan( sin((1−N)φ) / ( (r/(eN)) − cos((1−N)φ) ) )
```

Angles are in degrees in the original source; use radians if your math library expects them.
