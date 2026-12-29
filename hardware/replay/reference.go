// Run from the Gopher2600 source tree, see README.md.
package main

import (
	"bufio"
	"fmt"
	"github.com/jetsetilly/gopher2600/cartridgeloader"
	"github.com/jetsetilly/gopher2600/environment"
	"github.com/jetsetilly/gopher2600/hardware"
	"github.com/jetsetilly/gopher2600/hardware/peripherals/controllers"
	"github.com/jetsetilly/gopher2600/hardware/riot/ports"
	"github.com/jetsetilly/gopher2600/hardware/riot/ports/plugging"
	"github.com/jetsetilly/gopher2600/hardware/television"
	"os"
	"strconv"
	"strings"
)

func check(e error) {
	if e != nil {
		panic(e)
	}
}

type row struct{ left, fire, reset bool }

func main() {
	if len(os.Args) < 4 {
		panic("expected cartridge, keys and output directory")
	}
	var upset, settled, coast, line bool
	event, count := 295, false
	for _, flag := range os.Args[4:] {
		switch {
		case strings.HasPrefix(flag, "--event=") && !count:
			n, err := strconv.Atoi(strings.TrimPrefix(flag, "--event="))
			check(err)
			if n < 175 || n > 502 {
				panic("event must be a loop visit from 175 to 502")
			}
			event, count = n, true
		case flag == "--line" && !line:
			line = true
		case flag == "--coast" && !coast:
			coast = true
		case flag == "--upset" && !upset:
			upset = true
		case flag == "--settled" && !settled:
			settled = true
		default:
			panic("unknown or repeated option")
		}
	}
	if count && !line {
		panic("--event requires --line")
	}
	f, e := os.Open(os.Args[2])
	check(e)
	defer f.Close()
	s := bufio.NewScanner(f)
	rows := make([]row, 0, 511)
	for s.Scan() {
		var k int
		_, err := fmt.Sscan(s.Text(), &k)
		check(err)
		if k < 0 || k > 7 {
			panic("expected only reset, left and fire")
		}
		rows = append(rows, row{k&2 != 0, k&4 != 0, k&1 != 0})
	}
	if line {
		if !coast || !settled || upset || len(rows) != 1172 {
			panic("--line needs --coast --settled and the 1172 held keys")
		}
	} else if coast {
		if !settled || upset || len(rows) < 684 || len(rows) > 5000 {
			panic("--coast needs --settled, no upset and 684 to 5000 keys")
		}
	} else if len(rows) != 508 {
		panic("508 keys required")
	}
	check(s.Err())
	first, last, limit := 176, 508, 6000000
	if line {
		first, last, limit = 493, 623, 8100000
	} else if coast {
		first, last, limit = len(rows)-131, len(rows)-1, len(rows)*13000
	} else if settled {
		first, last, limit = 490, 700, 11000000
	}
	// Release both controls after the tape ends.
	if len(rows) <= last {
		rows = append(rows, make([]row, last+1-len(rows))...)
	}
	tv, e := television.NewTelevision("NTSC")
	check(e)
	defer tv.End()
	tv.SetFPSLimit(false)
	v, e := hardware.NewVCS(environment.MainEmulation, tv, nil, nil)
	check(e)
	v.Env.Normalise()
	cart, e := cartridgeloader.NewLoaderFromFilename(os.Args[1], "AUTO", "AUTO", nil, tv)
	check(e)
	defer cart.Close()
	check(v.AttachCartridge(cart, nil))
	p := v.RIOT.Ports
	sticks := []plugging.PortID{plugging.PortLeft, plugging.PortRight}
	for _, id := range sticks {
		check(p.Plug(id, controllers.NewStick))
	}
	send := func(id plugging.PortID, ev ports.Event, d ports.EventData) {
		_, e := p.HandleInputEvent(ports.InputEvent{Port: id, Ev: ev, D: d})
		check(e)
	}
	send(plugging.PortPanel, ports.PanelSetColor, true)
	send(plugging.PortPanel, ports.PanelSetPlayer0Pro, true)
	send(plugging.PortPanel, ports.PanelSetPlayer1Pro, true)
	var image [262 * 228]byte
	pass, instructions := 0, 0
	tick := func(cpu bool) error {
		signal := tv.GetLastSignal()
		if !signal.VBlank && signal.Index >= 0 && signal.Index < len(image) {
			image[signal.Index] = byte(signal.Color) | 1
		}
		return nil
	}
	for steps := 0; steps < limit; steps++ {
		if v.CPU.RdyFlg && v.CPU.PC.Value() == 0xf016 {
			if count && (pass == event || pass == 502 || pass == 503 || pass == 623) {
				fmt.Fprintln(os.Stderr, "boundary", pass, instructions)
			}
			if line && pass == event {
				ram := v.Mem.RAM.RAM
				if ram[58] >= 64 || ram[82] != 0 || ram[84] != 0 || ram[13] != 0 {
					panic("expected a running car with distance bit 14 clear")
				}
				if pass == 295 && (ram[58] != 8 || ram[66] != 160) {
					panic("expected 2208 units on the two-gear run")
				}
				ram[58] ^= 64
			}
			if upset && pass == 295 {
				ram := v.Mem.RAM.RAM
				if ram[58] != 13 || ram[66] != 60 || ram[82] != 0 || ram[84] != 0 {
					panic("wrong state at intervention")
				}
				ram[58] ^= 2
			}
			if upset && pass == 504 {
				ram := v.Mem.RAM.RAM
				if ram[58] != 97 || ram[66] != 104 || ram[82] != 1 || ram[84] != 0 {
					panic("expected a clean finish")
				}
			}
			if settled && pass >= first {
				// At the loop boundary RAM may already be ahead of the picture.
				ram := v.Mem.RAM.RAM
				fmt.Printf("%d %02x%02x%02x %d %d %d %d\n", pass,
					ram[51], ram[53], ram[55], ram[82], 256*int(ram[58])+int(ram[66]), ram[84], ram[13])
			}
			if pass >= first {
				check(os.WriteFile(fmt.Sprintf("%s/%03d.bin", os.Args[3], pass), image[:], 0600))
			}
			if pass == last {
				return
			}
			image = [262 * 228]byte{}
			pass++
			r := rows[pass]
			send(plugging.PortPanel, ports.PanelReset, r.reset)
			level := ports.DataStickFalse
			if r.left {
				// DataStickTrue toggles. These rows are held levels.
				level = ports.DataStickSet
			}
			send(plugging.PortLeft, ports.Left, level)
			send(plugging.PortLeft, ports.Fire, r.fire)
		}
		if v.CPU.RdyFlg {
			instructions++
		}
		check(v.Step(tick))
	}
	panic("timeout")
}
