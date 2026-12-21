"""Wrap the lower inclined return around the unchanged spiral."""
import spiral_path
from math import floor
bend=[
 (-7.65,6.9,6.93),(-5.7,6.1,5.96),(-3.49,5.62,5.72),
 (-.47,5.38,6.04),(2.37,6.03,6.12),(5.21,7.44,5.58),
 (8.02,8.21,4.88),(10.63,7.72,4.31),(12.54,5.68,3.91),
 (13.23,2.75,3.66),(13.36,-.24,3.57),(13.09,-3.46,3.64),
 (12.04,-6.16,3.88),(10.24,-7.79,4.16),(7.81,-8.33,4.41),
 (4.03,-8.09,5.09),(.94,-7.83,6.34),(-3.29,-7.14,7.28),
 (-6.82,-6.08,6.78),(-9.60,-4.48,5.58),(-10.56,-2.16,5.11),
 (-10.0,.27,5.54),(-8.25,1.92,6.44)]
def raw(t,k):
    if k!=2:return spiral_path.raw(t,k)
    u=t*(len(bend)-1)
    i=min(floor(u),len(bend)-2)
    f=u-i
    def pt(j):
        if j<0:return tuple(2*a-b for a,b in zip(bend[0],bend[1]))
        if j>=len(bend):return tuple(2*a-b for a,b in zip(bend[-1],bend[-2]))
        return bend[j]
    return tuple(b+.5*f*(c-a+f*(2*a-5*b+4*c-d+f*(3*(b-c)+d-a))) for a,b,c,d in zip(*(pt(i+j) for j in (-1,0,1,2))))
