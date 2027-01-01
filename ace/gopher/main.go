// gref: replays a dragster-ace recording on Gopher2600, the reference emulator.
//
//	gref -rom rom.a26 -rec file.rec [-cycles N] [-trace out.bin -from C -to C] [-code code778.txt] ...
//
// A recording is text. Every line is "<kind> <cycle> <hex>":
//
//	A  the eight joystick lines as the RIOT sees them (SWCHA input), high nibble is the left port
//	F  the six INPT lines, bit i set = INPTi high (bit 4 and 5 are the fire buttons, high = released)
//	B  the console switches (SWCHB input): bit0 reset, bit1 select, bit3 colour, bit6/7 difficulty
//	X  "X <cycle> <addr> <bit>": turn over one bit of RAM, once
//	J  "J <cycle> 0": the JSR that starts after this cycle stores its low byte one slot too low (the
//	   slot it should have used keeps its old value) and leaves S one lower: the t53 experiment's outcome
//
// Cycle n is the n-th CPU clock since power-on, counted from 1. A line with cycle n takes effect
// after cycle n has completed and before cycle n+1 begins.
package main

import (
	"bufio"
	"encoding/binary"
	"flag"
	"fmt"
	"hash/fnv"
	"os"
	"strconv"
	"strings"

	"github.com/jetsetilly/gopher2600/cartridgeloader"
	"github.com/jetsetilly/gopher2600/environment"
	"github.com/jetsetilly/gopher2600/hardware"
	"github.com/jetsetilly/gopher2600/hardware/memory/chipbus"
	"github.com/jetsetilly/gopher2600/hardware/riot/ports"
	"github.com/jetsetilly/gopher2600/hardware/television/signal"
	"github.com/jetsetilly/gopher2600/hardware/tia/audio/mix"
	"github.com/jetsetilly/gopher2600/hardware/riot/ports/plugging"
	"github.com/jetsetilly/gopher2600/hardware/television"
)

func check(e error) {
	if e != nil {
		panic(e)
	}
}

// bot is a device plugged into one controller port. It drives the four direction lines, the fire
// line and the two paddle lines, and nothing else.
type bot struct {
	port  plugging.PortID
	bus   ports.PeripheralBus
	lines uint8 // upper nibble
	inpt  [3]bool
}

func newBot(_ *environment.Environment, port plugging.PortID, bus ports.PeripheralBus) ports.Peripheral {
	b := &bot{port: port, bus: bus, lines: 0xf0}
	b.inpt[2] = true
	b.write()
	return b
}
func (b *bot) regs() [3]chipbus.Register {
	if b.port == plugging.PortLeft {
		return [3]chipbus.Register{chipbus.INPT0, chipbus.INPT1, chipbus.INPT4}
	}
	return [3]chipbus.Register{chipbus.INPT2, chipbus.INPT3, chipbus.INPT5}
}
func (b *bot) write() {
	b.bus.WriteSWCHx(b.port, b.lines)
	for i, r := range b.regs() {
		v := uint8(0)
		if b.inpt[i] {
			v = 0x80
		}
		b.bus.WriteINPTx(r, v)
	}
}
func (b *bot) String() string                                     { return "bot" }
func (b *bot) Reset()                                             { b.write() }
func (b *bot) Unplug()                                            {}
func (b *bot) Snapshot() ports.Peripheral                         { n := *b; return &n }
func (b *bot) Plumb(bus ports.PeripheralBus)                      { b.bus = bus }
func (b *bot) PortID() plugging.PortID                            { return b.port }
func (b *bot) ID() plugging.PeripheralID                          { return plugging.PeriphStick }
func (b *bot) HandleEvent(ports.Event, ports.EventData) (bool, error) { return false, nil }
func (b *bot) Step()                                              {}
func (b *bot) IsActive() bool                                     { return false }

// The device keeps driving its lines whatever the RIOT does with its own registers.
func (b *bot) Update(chipbus.ChangedRegister) bool {
	b.write()
	return false
}

// sound: every sample Gopher2600's TIA produces (two per scanline), mixed to mono, as signed 16-bit
type sound struct{ w *bufio.Writer }

func (a *sound) SetAudio(sig []signal.AudioSignalAttributes) error {
	for _, s := range sig {
		v := mix.Mono(s.AudioChannel0, s.AudioChannel1)
		a.w.WriteByte(byte(v))
		a.w.WriteByte(byte(uint16(v) >> 8))
	}
	return nil
}
func (a *sound) EndMixing() error { return a.w.Flush() }
func (a *sound) Reset()           {}

type event struct {
	kind  byte
	cycle uint64
	v     uint64
	bit   int
}

// the recording is read as the run goes, so its size does not matter
type reader struct {
	s    *bufio.Scanner
	next event
	have bool
	last uint64
}

func open(name string) *reader {
	f, e := os.Open(name)
	check(e)
	r := &reader{s: bufio.NewScanner(f)}
	r.s.Buffer(make([]byte, 1<<16), 1<<16)
	r.advance()
	return r
}

func (r *reader) advance() {
	r.have = false
	for r.s.Scan() {
		t := strings.Fields(r.s.Text())
		if len(t) == 0 || t[0][0] == '#' {
			continue
		}
		var ev event
		ev.kind = t[0][0]
		var err error
		ev.cycle, err = strconv.ParseUint(t[1], 10, 64)
		check(err)
		ev.v, err = strconv.ParseUint(t[2], 16, 64)
		check(err)
		if ev.kind == 'X' {
			ev.bit, err = strconv.Atoi(t[3])
			check(err)
		}
		if ev.cycle < r.last {
			panic("recording is not in time order")
		}
		r.last = ev.cycle
		r.next, r.have = ev, true
		return
	}
	check(r.s.Err())
}

func main() {
	romName := flag.String("rom", "rom.a26", "cartridge")
	recName := flag.String("rec", "", "recording")
	cycles := flag.Uint64("cycles", 0, "stop after this many CPU cycles")
	traceName := flag.String("trace", "", "write one record per instruction")
	from := flag.Uint64("from", 0, "first cycle to trace")
	to := flag.Uint64("to", ^uint64(0), "last cycle to trace")
	fullRAM := flag.Bool("fullram", false, "with -trace: follow every record with the 128 bytes of RAM")
	text := flag.Bool("text", false, "trace as text")
	codeName := flag.String("code", "", "list of cartridge instruction addresses; report the first instruction outside it")
	stopOutside := flag.Bool("stop-outside", false, "stop at the first instruction outside the list")
	stopPC := flag.Int("stop-pc", -1, "stop when an instruction starts at this address after the flip")
	ramName := flag.String("ram", "", "write the 128 bytes of RAM at the end")
	firstPC := flag.Int("first-pc", -1, "with -first-ram: the address to watch for after the flip")
	firstRAM := flag.String("first-ram", "", "write the 128 bytes of RAM when an instruction first starts at -first-pc after the flip")
	videoName := flag.String("video", "", "write raw RGB24 frames, 160 x lines, from -video-from")
	videoFrom := flag.Uint64("video-from", 0, "first cycle of video")
	videoLines := flag.Int("video-lines", 262, "scanlines per frame written")
	videoTop := flag.Int("video-top", 0, "first scanline written")
	ramsName := flag.String("rams", "", "with -video: write the 128 bytes of RAM at the end of every frame written")
	panelOn := flag.Bool("panel", false, "with -video: frames are 480 wide, the picture doubled and an input panel to its right")
	audioName := flag.String("audio", "", "write the TIA sound: raw signed 16-bit mono, two samples per scanline (31400 Hz)")
	frameLog := flag.String("frames", "", "write one line per television frame: cycle at its start and scanline count")
	noFlip := flag.Bool("noflip", false, "ignore X and J lines")
	collName := flag.String("coll", "", "log every change of the eight TIA collision registers: cycle, register, value")
	flag.Parse()

	evs := open(*recName)
	code := map[uint16]bool{}
	if *codeName != "" {
		d, e := os.ReadFile(*codeName)
		check(e)
		for _, t := range strings.Fields(string(d)) {
			a, e := strconv.ParseUint(t, 16, 16)
			check(e)
			code[uint16(a)] = true
		}
	}

	tv, e := television.NewTelevision("NTSC")
	check(e)
	defer tv.End()
	tv.SetFPSLimit(false)
	v, e := hardware.NewVCS(environment.MainEmulation, tv, nil, nil)
	check(e)
	v.Env.Normalise()
	cart, e := cartridgeloader.NewLoaderFromFilename(*romName, "AUTO", "AUTO", nil, tv)
	check(e)
	defer cart.Close()
	check(v.AttachCartridge(cart, nil))
	p := v.RIOT.Ports
	check(p.Plug(plugging.PortLeft, newBot))
	check(p.Plug(plugging.PortRight, newBot))
	left, right := p.LeftPlayer.(*bot), p.RightPlayer.(*bot)
	panel := func(b uint8) {
		send := func(ev ports.Event, d bool) {
			_, e := p.HandleInputEvent(ports.InputEvent{Port: plugging.PortPanel, Ev: ev, D: d})
			check(e)
		}
		send(ports.PanelReset, b&1 == 0)
		send(ports.PanelSelect, b&2 == 0)
		send(ports.PanelSetColor, b&8 != 0)
		send(ports.PanelSetPlayer0Pro, b&0x40 != 0)
		send(ports.PanelSetPlayer1Pro, b&0x80 != 0)
	}
	ram := v.Mem.RAM.RAM

	var cyc uint64
	next := 0
	flips := 0
	var jPend int
	var jS0, jOld uint8
	var in inputs
	curA, curF, curB := uint8(0xff), uint8(0x3f), uint8(0xff)
	heldFrom := uint64(0)
	// held adds the time since the last call to the count of every joystick line that is low
	held := func(now uint64) {
		for b := 0; b < 8; b++ {
			if curA&(1<<b) == 0 {
				in.low[b] += now - heldFrom
			}
		}
		in.cycles += now - heldFrom
		heldFrom = now
	}
	apply := func() {
		for evs.have && evs.next.cycle <= cyc {
			ev := evs.next
			next++
			evs.advance()
			in.changes++
			switch ev.kind {
			case 'A':
				held(cyc)
				curA = uint8(ev.v)
				for port := 0; port < 2; port++ {
					n := curA >> (4 * port) & 15
					if (n&1 == 0) != (n&2 == 0) || (n&4 == 0) != (n&8 == 0) {
						in.lean[port] = n
					}
				}
				left.lines = uint8(ev.v) & 0xf0
				right.lines = uint8(ev.v) << 4
				left.bus.WriteSWCHx(left.port, left.lines)
				right.bus.WriteSWCHx(right.port, right.lines)
			case 'F':
				curF = uint8(ev.v)
				left.inpt = [3]bool{ev.v&1 != 0, ev.v&2 != 0, ev.v&16 != 0}
				right.inpt = [3]bool{ev.v&4 != 0, ev.v&8 != 0, ev.v&32 != 0}
				left.write()
				right.write()
			case 'B':
				curB = uint8(ev.v)
				panel(uint8(ev.v))
			case 'X':
				if !*noFlip {
					ram[ev.v&127] ^= 1 << ev.bit
					flips++
				}
			case 'J':
				if !*noFlip {
					jPend, jS0 = 1, v.CPU.SP.Value()
					jOld = ram[(jS0-1)&127]
					flips++
				}
			default:
				panic("unknown line in recording")
			}
		}
	}
	apply() // cycle 0

	var trace *bufio.Writer
	if *traceName != "" {
		f, e := os.Create(*traceName)
		check(e)
		defer f.Close()
		trace = bufio.NewWriterSize(f, 1<<20)
		defer trace.Flush()
	}
	var video *bufio.Writer
	if *videoName != "" {
		f, e := os.Create(*videoName)
		check(e)
		defer f.Close()
		video = bufio.NewWriterSize(f, 1<<22)
		defer video.Flush()
	}
	var rams *bufio.Writer
	if *ramsName != "" {
		f, e := os.Create(*ramsName)
		check(e)
		defer f.Close()
		rams = bufio.NewWriterSize(f, 1<<20)
		defer rams.Flush()
	}
	if *audioName != "" {
		f, e := os.Create(*audioName)
		check(e)
		defer f.Close()
		snd := &sound{w: bufio.NewWriterSize(f, 1<<20)}
		defer snd.w.Flush()
		tv.AddAudioMixer(snd)
	}
	var flog *bufio.Writer
	if *frameLog != "" {
		f, e := os.Create(*frameLog)
		check(e)
		defer f.Close()
		flog = bufio.NewWriter(f)
		defer flog.Flush()
	}

	// the picture: one byte per colour clock, by television coordinates
	const W, H = 228, 320
	img := make([]uint8, W*H)
	outW := 160
	if *panelOn {
		outW = 320 + panelW
	}
	rgb := make([]byte, outW*3*(*videoLines))
	cv := canvas{px: rgb, stride: outW, x0: 320, h: *videoLines}
	lastFrame := -1
	frameStart := uint64(0)
	pixel := func() {
		c := tv.GetCoords()
		if c.Frame != lastFrame {
			if lastFrame >= 0 {
				if flog != nil {
					fmt.Fprintf(flog, "%d %d %d\n", lastFrame, frameStart, lastLines+1)
				}
				if video != nil && frameStart >= *videoFrom {
					for y := 0; y < *videoLines; y++ {
						for x := 0; x < 160; x++ {
							r, g, b := palette(img[(y+*videoTop)*W+68+x])
							if *panelOn {
								o := (y*outW + 2*x) * 3
								rgb[o], rgb[o+1], rgb[o+2], rgb[o+3], rgb[o+4], rgb[o+5] = r, g, b, r, g, b
							} else {
								o := (y*160 + x) * 3
								rgb[o], rgb[o+1], rgb[o+2] = r, g, b
							}
						}
					}
					if *panelOn {
						held(cyc)
						cv.draw(&in)
					}
					video.Write(rgb)
					if rams != nil {
						rams.Write(ram)
					}
				}
				for i := range img {
					img[i] = 0
				}
			}
			lastFrame = c.Frame
			frameStart = cyc
			in.changes = 0
			held(cyc)
			in.low = [8]uint64{}
			in.cycles = 0
		}
		lastLines = c.Scanline
		if c.Clock == 0 && c.Scanline == *videoTop+20+(c.Frame*53)%150 {
			in.a, in.f, in.b = curA, curF, curB
		}
		s := tv.GetLastSignal()
		if c.Scanline >= 0 && c.Scanline < H && c.Clock+68 >= 0 && c.Clock+68 < W {
			col := uint8(s.Color)
			if s.VBlank || s.Color == signal.ZeroBlack { // ZeroBlack: the blank after an HMOVE
				col = 0
			}
			img[c.Scanline*W+c.Clock+68] = col
		}
	}
	var clog *bufio.Writer
	if *collName != "" {
		f, e := os.Create(*collName)
		check(e)
		defer f.Close()
		clog = bufio.NewWriter(f)
		defer clog.Flush()
	}
	var lastColl [8]uint8
	tick := func(cpu bool) error {
		if video != nil || flog != nil {
			pixel()
		}
		if cpu {
			cyc++
			if clog != nil {
				for i := range lastColl {
					if c := v.Mem.TIA.ChipRefer(chipbus.CXM0P + chipbus.Register(i)); c != lastColl[i] {
						lastColl[i] = c
						fmt.Fprintf(clog, "%d %d %02x\n", cyc, i, c)
					}
				}
			}
			apply()
		}
		return nil
	}

	outside := false
	th := uint64(1469598103934665603)
	var rec [24]byte
	for *cycles == 0 || cyc < *cycles {
		if v.CPU.RdyFlg && v.CPU.LastResult.Final {
			if jPend == 1 {
				jPend = 2 // the JSR runs next
			} else if jPend == 2 {
				jPend = 0
				lo := ram[(jS0-1)&127]
				ram[(jS0-1)&127] = jOld
				ram[(jS0-2)&127] = lo
				v.CPU.SP.Load(jS0 - 3)
			}
			pc := v.CPU.PC.Value()
			h := fnv.New32a()
			h.Write(ram)
			binary.LittleEndian.PutUint64(rec[0:], cyc)
			binary.LittleEndian.PutUint16(rec[8:], pc)
			rec[10], rec[11], rec[12], rec[13] = v.CPU.A.Value(), v.CPU.X.Value(), v.CPU.Y.Value(), v.CPU.SP.Value()
			rec[14], rec[15], rec[16], rec[17] = v.CPU.Status.Value()&0xcf, v.Mem.RIOT.ChipRefer(chipbus.INTIM), v.Mem.LastCPUData, 0
			binary.LittleEndian.PutUint32(rec[18:], h.Sum32())
			rec[22], rec[23] = 0, 0
			for _, b := range rec {
				th ^= uint64(b)
				th *= 1099511628211
			}
			if trace != nil && cyc >= *from && cyc <= *to {
				if *text {
					fmt.Fprintf(trace, "%d %04X a%02X x%02X y%02X s%02X p%02X t%02X b%02X r%08X\n", cyc, pc, v.CPU.A.Value(), v.CPU.X.Value(), v.CPU.Y.Value(), v.CPU.SP.Value(), v.CPU.Status.Value()&0xcf, v.Mem.RIOT.ChipRefer(chipbus.INTIM), v.Mem.LastCPUData, h.Sum32())
				} else {
					trace.Write(rec[:])
					if *fullRAM {
						trace.Write(ram)
					}
				}
			}
			if len(code) > 0 && !outside && !code[pc] {
				outside = true
				fmt.Printf("first instruction outside the cartridge's code: PC=%04X at cycle %d (flips so far: %d)\n", pc, cyc, flips)
				if *stopOutside {
					break
				}
			}
			if *firstPC >= 0 && flips > 0 && int(pc) == *firstPC && *firstRAM != "" {
				fmt.Printf("first instruction at PC=%04X at cycle %d\n", pc, cyc)
				check(os.WriteFile(*firstRAM, ram, 0644))
				*firstRAM = ""
			}
			if *stopPC >= 0 && flips > 0 && int(pc) == *stopPC {
				fmt.Printf("stopped at PC=%04X at cycle %d\n", pc, cyc)
				break
			}
			if v.CPU.Jammed {
				fmt.Printf("CPU jammed at PC=%04X at cycle %d\n", pc, cyc)
				break
			}
		}
		check(v.Step(tick))
	}
	if len(code) > 0 && !outside {
		fmt.Printf("every instruction started inside the cartridge's code, %d cycles, flips: %d\n", cyc, flips)
	}
	fmt.Printf("end: cycle %d PC=%04X A=%02X X=%02X Y=%02X S=%02X P=%02X INTIM=%02X events %d flips %d\n", cyc, v.CPU.PC.Value(), v.CPU.A.Value(), v.CPU.X.Value(), v.CPU.Y.Value(), v.CPU.SP.Value(), v.CPU.Status.Value(), v.Mem.RIOT.ChipRefer(chipbus.INTIM), next, flips)
	fmt.Printf("trace hash %016x\n", th)
	t := ""
	for i := 0; i < 16; i++ {
		t += fmt.Sprintf("%02X ", v.Mem.TIA.ChipRefer(chipbus.CXM0P+chipbus.Register(i)))
	}
	fmt.Println("tia read registers:", t)
	if *ramName != "" {
		check(os.WriteFile(*ramName, ram, 0644))
	}
}

var lastLines int
