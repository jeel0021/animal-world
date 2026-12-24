"""The approved picture and the hand-built crossroads share this datum."""
import numpy as np

METRES_PER_PIXEL = 2

def world(p):
    return (np.asarray(p, float)-[491, 684.5])*METRES_PER_PIXEL+[40, -20]

def pixels(x, z):
    return (x-40)/METRES_PER_PIXEL+491, (z+20)/METRES_PER_PIXEL+684.5
