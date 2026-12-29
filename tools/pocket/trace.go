// Build from the pinned Gopher2600 checkout. Capture the complete RAM
// at the requested instruction addresses, up to the final address.
package main

import (
	"bufio"
	"encoding/binary"
	"fmt"
	"image"
	"image/png"
	"os"
	"strconv"

	"github.com/jetsetilly/gopher2600/cartridgeloader"
	"github.com/jetsetilly/gopher2600/environment"
	"github.com/jetsetilly/gopher2600/hardware"
	"github.com/jetsetilly/gopher2600/hardware/television"
	"github.com/jetsetilly/gopher2600/hardware/television/signal"
	"github.com/jetsetilly/gopher2600/hardware/television/specification"
)

func check(err error) {
	if err != nil {
		panic(err)
	}
}

func main() {
	if len(os.Args) < 3 {
		panic("expected ROM and one or more checkpoint PCs")
	}
	frames := os.Args[2] == "--frames"
	if frames {
		os.Args = append(os.Args[:2], os.Args[3:]...)
		if len(os.Args) != 3 {
			panic("expected ROM --frames frame-PC")
		}
	}
	watch := map[uint16]bool{}
	var last uint16
	for _, text := range os.Args[2:] {
		n, err := strconv.ParseUint(text, 0, 16)
		check(err)
		last = uint16(n)
		watch[last] = true
	}
	tv, err := television.NewTelevision("NTSC")
	check(err)
	defer tv.End()
	tv.SetFPSLimit(false)
	v, err := hardware.NewVCS(environment.MainEmulation, tv, nil, nil)
	check(err)
	v.Env.Normalise()
	cart, err := cartridgeloader.NewLoaderFromFilename(os.Args[1], "AUTO", "AUTO", nil, tv)
	check(err)
	defer cart.Close()
	check(v.AttachCartridge(cart, nil))
	for i := range v.Mem.RAM.RAM {
		v.Mem.RAM.RAM[i] = byte(255 - i)
	}

	w := bufio.NewWriter(os.Stdout)
	var clocks uint32
	var active bool
	var samples []byte
	var count int
	var origin uint32
	tick := func(cpu bool) error {
		if active {
			s := tv.GetLastSignal()
			if !s.VBlank && s.Index >= 0 && s.Index%228 >= 68 {
				samples = append(samples, byte(s.Color))
			}
		}
		if cpu {
			clocks++
		}
		return nil
	}
	for steps := uint32(0); steps < 1500000; {
		if v.CPU.RdyFlg {
			pc := v.CPU.PC.Value()
			if frames && pc == last {
				if active {
					if clocks-origin != 262*76 || len(samples) != 192*160 {
						panic(fmt.Sprintf("%d clocks and %d pixels", clocks-origin, len(samples)))
					}
					_, err = w.Write(samples)
					check(err)
					if count == 9 {
						check(w.Flush())
						if file := os.Getenv("POCKET_PNG"); file != "" {
							check(snapshot(file, samples))
						}
						return
					}
				}
				count++
				active = count >= 8
				samples = samples[:0]
				origin = clocks
			} else if watch[pc] {
				check(binary.Write(w, binary.LittleEndian, pc))
				check(binary.Write(w, binary.LittleEndian, steps))
				check(binary.Write(w, binary.LittleEndian, clocks))
				_, err = w.Write(v.Mem.RAM.RAM)
				check(err)
				if pc == last {
					check(w.Flush())
					return
				}
			}
			steps++
		}
		check(v.Step(tick))
		if clocks > 5000000 {
			break
		}
	}
	panic(fmt.Sprintf("no report after %d clocks", clocks))
}

func snapshot(file string, pixels []byte) error {
	out, err := os.OpenFile(file, os.O_WRONLY|os.O_CREATE|os.O_EXCL, 0600)
	if err != nil {
		return err
	}
	picture := image.NewRGBA(image.Rect(0, 0, 800, 576))
	for y := 0; y < 576; y++ {
		for x := 0; x < 800; x++ {
			picture.SetRGBA(x, y, specification.SpecNTSC.GetColor(signal.ColorSignal(pixels[(y/3)*160+x/5])))
		}
	}
	if err := png.Encode(out, picture); err != nil {
		out.Close()
		return err
	}
	return out.Close()
}
