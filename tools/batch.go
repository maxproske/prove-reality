// Search game 1 input restrictions in batches. See src/search.rt and src/restrict.rt.
// This is a candidate generator. Use Rattle to certify a bound.
package main

import (
	"bufio"
	"fmt"
	"math/bits"
	"os"
	"strconv"
	"strings"
)

const (
	turns  = 167
	finish = 24832
	stride = 5 * 32 * 2 * 8
	states = 256 * stride
)

// Within each speed, use the same order for all 512 starts of gear zero.
func step(id, action int) int {
	speed, gear, tach, clutch, frame := id/stride, id/512%5, id/16%32, id/8%2, (id+1)%8
	drive := gear
	if clutch != 0 {
		drive = 0
	}
	period := 1 << max(0, drive-1)
	if frame%period == 0 {
		rate := 1
		if drive == 0 {
			rate = 3
		}
		if action&1 != 0 {
			tach += rate
		} else {
			tach = max(0, tach-rate)
		}
		if tach >= 32 {
			return states
		}
	}
	if drive != 0 {
		top := tach * period
		if tach >= 20 {
			top += period / 2
		}
		if top-speed >= 16 {
			tach--
		}
		if speed < top {
			speed += 2
		} else if speed > top {
			speed--
		}
	}
	if clutch != 0 && action < 2 && gear < 4 {
		gear++
	}
	return speed*stride + gear*512 + tach*16 + (action>>1)*8 + frame
}

// At turn t speed s, earlier speeds cannot exceed s+1 per turn
// backwards, later speeds s+2 per turn forwards. The highest ceiling
// is 252 and acceleration can overshoot it by one from below.
func ceiling(t, s int) int {
	d := 0
	for j := 0; j < turns; j++ {
		d += min(253, 2*j, s+max(t-j, 2*(j-t)))
	}
	return d
}

type car struct{ id, distance, parent int }
type search struct {
	edge   [states][4]int32
	tail   [turns + 1][states + 1]uint16
	prefix [turns][]car
	best   [states]int
}

func prepare() *search {
	b := new(search)
	for i := range b.edge {
		for a := range b.edge[i] {
			b.edge[i][a] = int32(step(i, a))
		}
	}
	// Omitted states cannot appear on any winning path. Their zero tail
	// (also the blown-engine sentinel) never overestimates distance.
	for t := turns - 1; t >= 0; t-- {
		next := &b.tail[t+1]
		for s := min(253, t*2); s >= 0 && ceiling(t, s) >= finish; s-- {
			for i := s * stride; i < (s+1)*stride; i++ {
				e := b.edge[i]
				b.tail[t][i] = uint16(s) + max(next[e[0]], next[e[1]], next[e[2]], next[e[3]])
			}
		}
	}
	for i := 0; i < 512; i++ {
		if b.tail[0][i] >= finish {
			b.prefix[0] = append(b.prefix[0], car{id: i})
		}
	}
	for t := 1; t < turns; t++ {
		b.prefix[t], _ = b.advance(nil, b.prefix[t-1], t-1, 15, false)
	}
	return b
}

// Merge identical cars by greatest distance. Store the index plus one
// so the winning predecessor can be updated in the same pass.
func (b *search) advance(out, in []car, t, mask int, survive bool) ([]car, bool) {
	out = out[:0]
	won := false
	for i, c := range in {
		d := c.distance + c.id/stride
		// Rules.run credits the current speed even if the engine blows.
		if d >= finish {
			won = true
			if !survive {
				break
			}
		}
		for m := uint(mask); m != 0; m &= m - 1 {
			a := bits.TrailingZeros(m)
			j := b.edge[c.id][a]
			if j == states || d+int(b.tail[t+1][j]) < finish {
				continue
			}
			k := b.best[j]
			if k == 0 {
				out = append(out, car{id: int(j), distance: d, parent: 4*i + a})
				b.best[j] = len(out)
			} else if d > out[k-1].distance {
				out[k-1].distance = d
				out[k-1].parent = 4*i + a
			}
		}
	}
	for _, v := range out {
		b.best[v.id] = 0
	}
	return out, won
}

type query struct{ lo, hi, mask int }
type witness struct {
	start, distance int
	keys            string
}

// The restricted frontier already has a winning continuation if nonempty.
// Walk its predecessor indices back to turn zero. After hi, follow any
// edge with sufficient remaining distance. In unrestricted play lifting
// off the gas always offers a surviving last action.
func (b *search) recover(path *[turns + 1][]car, q query) witness {
	var keys [turns]byte
	seed := uint32((q.lo*(turns+1)+q.hi)*16 + q.mask)
	i := int(seed) % len(path[q.hi])
	c := path[q.hi][i]
	for t := q.hi; t > 0; t-- {
		p := path[t][i].parent
		keys[t-1] = '0' + byte(p%4)
		i = p / 4
	}
	start := path[0][i].id
	id, d := c.id, c.distance
suffix:
	for t := q.hi; t < turns; t++ {
		d += id / stride
		// Rotate choices to sample different legal suffixes across intervals.
		seed = 1664525*seed + 1013904223
		for k := 0; k < 4; k++ {
			a := (int(seed>>30) + k) % 4
			j := int(b.edge[id][a])
			if j != states && d+int(b.tail[t+1][j]) >= finish {
				keys[t] = '0' + byte(a)
				id = j
				continue suffix
			}
		}
		panic("no surviving suffix")
	}
	return witness{start, d, string(keys[:])}
}

// Group by lo and mask. Reuse the unrestricted path up to lo and
// extend one restricted path to the largest requested hi in each group.
func (b *search) evaluate(queries []query, tapes bool) ([turns][16]int, map[query]witness) {
	var end [turns][16]int
	var requested [turns][16][turns + 1]bool
	for _, q := range queries {
		end[q.lo][q.mask] = max(end[q.lo][q.mask], q.hi)
		requested[q.lo][q.mask][q.hi] = true
	}
	answers := make(map[query]witness)
	var path, scratch [turns + 1][]car
	for lo, row := range end {
		path[lo] = b.prefix[lo]
		for mask, hi := range row {
			for t := lo; t < hi; t++ {
				out, won := b.advance(scratch[t+1], path[t], t, mask, tapes)
				scratch[t+1] = out
				if len(out) == 0 {
					if !won {
						end[lo][mask] = t
					}
					break
				}
				path[t+1] = out
				if tapes && requested[lo][mask][t+1] {
					q := query{lo, t + 1, mask}
					answers[q] = b.recover(&path, q)
				}
			}
		}
	}
	return end, answers
}

func parse(line string) (query, bool) {
	fields := strings.Fields(line)
	if len(fields) != 3 {
		return query{}, false
	}
	lo, e1 := strconv.ParseInt(fields[0], 0, 32)
	hi, e2 := strconv.ParseInt(fields[1], 0, 32)
	mask, e3 := strconv.ParseInt(fields[2], 0, 32)
	return query{int(lo), int(hi), int(mask)}, e1 == nil && e2 == nil && e3 == nil && 0 <= lo && lo < hi && hi <= turns && 1 <= mask && mask <= 15
}

func main() {
	tapes := len(os.Args) == 2 && os.Args[1] == "-tape"
	if len(os.Args) > 1 && !tapes {
		fmt.Fprintln(os.Stderr, "usage: batch [-tape] < queries")
		os.Exit(2)
	}
	in := bufio.NewScanner(os.Stdin)
	var queries []query
	for in.Scan() {
		q, valid := parse(in.Text())
		if !valid {
			fmt.Fprintf(os.Stderr, "line %d: expected lo hi mask with 0 <= lo < hi <= 167, 1 <= mask <= 15\n", len(queries)+1)
			os.Exit(2)
		}
		queries = append(queries, q)
	}
	if err := in.Err(); err != nil {
		panic(err)
	}
	if len(queries) == 0 {
		return
	}
	b := prepare()
	result, results := b.evaluate(queries, tapes)
	out := bufio.NewWriter(os.Stdout)
	for _, q := range queries {
		ok := 0
		if result[q.lo][q.mask] >= q.hi {
			ok = 1
		}
		fmt.Fprint(out, q.lo, q.hi, q.mask, ok)
		if tapes && ok == 1 {
			if w, found := results[q]; found {
				id, keys, d := w.start, w.keys, w.distance
				fmt.Fprint(out, " ", id%8, " ", id/16%32, " ", id/8%2, " ", d, " ", keys)
			} else {
				fmt.Fprint(out, " no-survivor")
			}
		}
		fmt.Fprintln(out)
	}
	if err := out.Flush(); err != nil {
		panic(err)
	}
}
