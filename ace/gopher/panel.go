package main

// The input panel drawn beside the picture with -panel: what the device on the two controller ports
// and the console switches are doing. It is 160 cells wide and as tall as the picture; the picture
// itself is written two cells per TIA pixel, so a frame is 480 cells wide.

type inputs struct {
	low     [8]uint64 // CPU cycles this frame that each SWCHA line was held low
	cycles  uint64    // CPU cycles this frame
	a, f, b uint8     // SWCHA lines, INPT lines and console switches at one instant of the frame
	lean    [2]uint8  // per port (0 right, 1 left): the last nibble that leans the stick some way
	changes int       // line changes during the frame
}

const panelW = 160

var font = map[rune][5]uint8{
	'A': {2, 5, 7, 5, 5}, 'B': {6, 5, 6, 5, 6}, 'C': {3, 4, 4, 4, 3}, 'D': {6, 5, 5, 5, 6}, 'E': {7, 4, 6, 4, 7},
	'F': {7, 4, 6, 4, 4}, 'G': {3, 4, 5, 5, 3}, 'H': {5, 5, 7, 5, 5}, 'I': {7, 2, 2, 2, 7}, 'J': {1, 1, 1, 5, 2},
	'K': {5, 5, 6, 5, 5}, 'L': {4, 4, 4, 4, 7}, 'M': {5, 7, 7, 5, 5}, 'N': {6, 5, 5, 5, 5}, 'O': {2, 5, 5, 5, 2},
	'P': {6, 5, 6, 4, 4}, 'Q': {2, 5, 5, 6, 3}, 'R': {6, 5, 6, 5, 5}, 'S': {3, 4, 2, 1, 6}, 'T': {7, 2, 2, 2, 2},
	'U': {5, 5, 5, 5, 7}, 'V': {5, 5, 5, 5, 2}, 'W': {5, 5, 7, 7, 5}, 'X': {5, 5, 2, 5, 5}, 'Y': {5, 5, 2, 2, 2},
	'Z': {7, 1, 2, 4, 7}, '0': {7, 5, 5, 5, 7}, '1': {2, 6, 2, 2, 7}, '2': {6, 1, 2, 4, 7}, '3': {6, 1, 2, 1, 6},
	'4': {5, 5, 7, 1, 1}, '5': {7, 4, 6, 1, 6}, '6': {3, 4, 7, 5, 7}, '7': {7, 1, 2, 2, 2}, '8': {7, 5, 7, 5, 7},
	'9': {7, 5, 7, 1, 6}, '/': {1, 1, 2, 4, 4}, '.': {0, 0, 0, 0, 2}, ':': {0, 2, 0, 2, 0}, '-': {0, 0, 7, 0, 0},
}

type canvas struct {
	px     []byte
	stride int // cells per row of the whole frame
	x0, h  int
}

type colour [3]byte

var (
	cBack  = colour{14, 14, 22}
	cDim   = colour{52, 52, 66}
	cText  = colour{190, 190, 205}
	cOn    = colour{90, 255, 130}
	cWhite = colour{255, 255, 255}
)

func (c *canvas) rect(x, y, w, h int, col colour) {
	for j := y; j < y+h; j++ {
		if j < 0 || j >= c.h {
			continue
		}
		for i := x; i < x+w; i++ {
			if i < 0 || i >= panelW {
				continue
			}
			o := (j*c.stride + c.x0 + i) * 3
			c.px[o], c.px[o+1], c.px[o+2] = col[0], col[1], col[2]
		}
	}
}

// text draws with glyph cells of 2x2, so a character is 6 wide and 10 high, 8 apart
func (c *canvas) text(x, y int, s string, col colour) {
	for _, ch := range s {
		if g, ok := font[ch]; ok {
			for r := 0; r < 5; r++ {
				for b := 0; b < 3; b++ {
					if g[r]&(4>>b) != 0 {
						c.rect(x+2*b, y+2*r, 2, 2, col)
					}
				}
			}
		}
		x += 8
	}
}

func lamp(on bool, lit colour) colour {
	if on {
		return lit
	}
	return cDim
}

func digits(n int) string {
	if n == 0 {
		return "0"
	}
	s := ""
	for n > 0 {
		s = string(rune('0'+n%10)) + s
		n /= 10
	}
	return s
}

// glow mixes the dim and the lit colour by the share of the frame a line was held
func glow(part, whole uint64, lit colour) colour {
	if whole == 0 {
		return cDim
	}
	var out colour
	for i := range out {
		out[i] = byte((uint64(cDim[i])*(whole-part) + uint64(lit[i])*part) / whole)
	}
	return out
}

// disc fills a circle given in screen pixels (a cell is 2 wide and 2.5 high)
func (c *canvas) disc(cx, cy, r float64, col colour) {
	for j := int((cy - r) / 2.5); j <= int((cy+r)/2.5)+1; j++ {
		for i := int((cx - r) / 2); i <= int((cx+r)/2)+1; i++ {
			dx, dy := float64(i)*2+1-cx, float64(j)*2.5+1.25-cy
			if dx*dx+dy*dy <= r*r {
				c.rect(i, j, 1, 1, col)
			}
		}
	}
}

func (c *canvas) draw(in *inputs) {
	c.rect(0, 0, panelW, c.h, cBack)
	// A joystick seen from above. A line pulled low is a direction pressed; SWCHA bits 7..4 are the
	// left port: right, left, down, up. The marks on the edges glow by the share of the frame each line was
	// held. The knob shows the lines at one instant of the frame; when the lines change faster than a hand
	// could move, that instant is the last one at which the four lines did not cancel out.
	stick := func(x0 int, base int, fire bool, name string) {
		now := in.a
		if in.changes > 100 {
			now = in.lean[0] | in.lean[1]<<4
		}
		share := func(bit int) float64 {
			if now&(1<<(base+bit)) == 0 {
				return 1
			}
			return 0
		}
		g := func(bit int) colour { return glow(in.low[base+bit], in.cycles, cOn) }
		c.text(x0-4, 8, name, cText)
		const w, h, y0 = 56, 45, 26
		c.rect(x0-1, y0-1, w+2, h+2, colour{70, 70, 80})
		c.rect(x0, y0, w, h, colour{34, 34, 40})
		cx, cy := float64(x0*2+w), float64(y0)*2.5+float64(h)*1.25
		c.rect(x0+w/2-5, y0+1, 10, 2, g(0))   // up
		c.rect(x0+w/2-5, y0+h-3, 10, 2, g(1)) // down
		c.rect(x0+1, y0+h/2-4, 2, 8, g(2))    // left
		c.rect(x0+w-3, y0+h/2-4, 2, 8, g(3))  // right
		c.disc(cx, cy, 36, colour{200, 95, 30})
		c.disc(cx, cy, 31, colour{16, 16, 20})
		kx, ky := cx+22*(share(3)-share(2)), cy+22*(share(1)-share(0))
		c.disc(kx, ky, 15, colour{120, 120, 132})
		c.disc(kx-3, ky-3, 7, colour{165, 165, 178})
		if fire {
			c.disc(cx-42, cy-42, 10, colour{255, 70, 55})
		} else {
			c.disc(cx-42, cy-42, 10, colour{105, 28, 24})
		}
	}
	stick(16, 4, in.f&0x10 == 0, "PLAYER 1")
	stick(88, 0, in.f&0x20 == 0, "PLAYER 2")
	c.text(8, 88, "RESET", cText)
	c.rect(52, 88, 10, 10, lamp(in.b&1 == 0, cOn))
	c.text(84, 88, "SELECT", cText)
	c.rect(136, 88, 10, 10, lamp(in.b&2 == 0, cOn))
	c.text(8, 150, "INPUT CHANGES", cText)
	c.text(8, 166, "PER SECOND "+digits(in.changes*60), cWhite)
}
