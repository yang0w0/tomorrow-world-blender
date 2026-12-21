"""One continuous rising rail, using the same low track and broad return as RailStudy."""
import photo_path as base
from math import floor
knots=[
 (9.75,-.48,2.88),(10.93,1.6,3.04),(10.94,4.42,3.34),
 (9.67,6.14,3.71),(7.89,6.03,4.13),(6.87,4.12,4.57),
 (6.79,1.3,4.96),(6.92,-1.66,5.25),(7.48,-4.22,5.85),
 (8.82,-5.84,7.36),(10.51,-5.29,9.55),(11.29,-3.15,10.94),
 (11.13,-.49,11.12),(10.03,1.64,10.28),(8.37,2.32,8.91),
 (6.88,1.17,7.75),(6.31,-1.18,7.43),(6.66,-3.74,7.86),
 (7.81,-5.24,8.98)]
def raw(t,k):
    if k!=3:return base.raw(t,k)
    u=t*(len(knots)-1)
    i=min(floor(u),len(knots)-2)
    f=u-i
    def pt(j):
        if j<0:return tuple(2*a-b for a,b in zip(knots[0],knots[1]))
        if j>=len(knots):return tuple(2*a-b for a,b in zip(knots[-1],knots[-2]))
        return knots[j]
    return tuple(b+.5*f*(c-a+f*(2*a-5*b+4*c-d+f*(3*(b-c)+d-a))) for a,b,c,d in zip(*(pt(i+j) for j in (-1,0,1,2))))
