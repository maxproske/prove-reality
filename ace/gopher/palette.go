package main

import "math"

// An approximate NTSC palette, for pictures only. Nothing is checked against these colours.
func palette(c uint8) (uint8, uint8, uint8) {
	h, l := int(c>>4), float64(c>>1&7)/7
	if h == 0 {
		g := uint8(255 * l)
		return g, g, g
	}
	y := 0.1 + 0.8*l
	ang := (float64(h-1)*-25.7 + 167) * math.Pi / 180
	u, w := 0.25*math.Cos(ang), 0.25*math.Sin(ang)
	cl := func(x float64) uint8 { return uint8(255 * math.Max(0, math.Min(1, x))) }
	return cl(y + 1.14*w), cl(y - 0.395*u - 0.581*w), cl(y + 2.03*u)
}
