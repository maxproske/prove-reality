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
)

func check(e error) {
	if e != nil {
		panic(e)
	}
}

type row struct{ left, fire, reset bool }

func main() {
	upset := len(os.Args) == 5 && os.Args[4] == "--upset"
	if len(os.Args) != 4 && !upset {
		panic("expected cartridge, keys, output and optional --upset")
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
		rows = append(rows, row{k&2 != 0, k&4 != 0, k&1 != 0})
	}
	if len(rows) != 508 {
		panic("508 keys required")
	}
	check(s.Err())
	rows = append(rows, row{}, row{}, row{})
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
	pass := 0
	tick := func(cpu bool) error {
		signal := tv.GetLastSignal()
		if !signal.VBlank && signal.Index >= 0 && signal.Index < len(image) {
			image[signal.Index] = byte(signal.Color) | 1
		}
		return nil
	}
	for steps := 0; steps < 6000000; steps++ {
		if v.CPU.RdyFlg && v.CPU.PC.Value() == 0xf016 {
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
			if pass >= 176 {
				check(os.WriteFile(fmt.Sprintf("%s/%03d.bin", os.Args[3], pass), image[:], 0600))
			}
			if pass == 508 {
				return
			}
			image = [262 * 228]byte{}
			pass++
			r := rows[pass]
			send(plugging.PortPanel, ports.PanelReset, r.reset)
			level := ports.DataStickFalse
			if r.left {
				level = ports.DataStickTrue
			}
			send(plugging.PortLeft, ports.Left, level)
			send(plugging.PortLeft, ports.Fire, r.fire)
		}
		check(v.Step(tick))
	}
	panic("timeout")
}
