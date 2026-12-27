"""The opening uses the final flight's traffic clock, but the same overcast
early light as the adjoining market. Apply only to this camera's exposure."""
sun=D.objects['云隙东光'].data
sun.animation_data_clear();sun.energy=2.09;sun.angle=.159
sun.color=(1.,.862,.731)
note('EARLY MARKET SKY',sun.energy,sun.angle)
