"""Restrained aligned facial expressions on one unchanged shaded Reyn portrait."""
from PIL import ImageDraw

def expressions(neutral):
 neutral=neutral.copy();d=ImageDraw.Draw(neutral)
 # Follow the tilt of the original eyes/chin, rather than a horizontal stamp.
 d.line([(179,127),(184,126),(189,125)],fill=(173,135,140,255),width=1)
 stern=neutral.copy();d=ImageDraw.Draw(stern)
 d.line([(179,127),(184,125),(189,124)],fill=(137,112,126,255),width=1)
 d.line([(176,93),(181,94),(184,95)],fill=(95,101,124,255),width=1)
 d.line([(158,102),(163,102),(166,104)],fill=(95,101,124,255),width=1)
 return neutral,stern
