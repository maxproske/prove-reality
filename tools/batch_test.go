package main

import "testing"

func TestBounds(t *testing.T) {
	b := prepare()
	// Check each clutch turn, and both sides of the known tail boundaries.
	var queries []query
	for k := 0; k < turns; k++ {
		queries = append(queries, query{k, k + 1, 12})
	}
	misses := []query{{0, 67, 5}, {67, 167, 10}, {151, 167, 1}, {133, 167, 1}, {133, 167, 2}, {133, 167, 4}, {133, 167, 8}, {133, 166, 2}}
	winners := []query{{152, 167, 1}, {134, 167, 4}, {0, 167, 6}, {0, 167, 15}, {133, 134, 4}}
	queries = append(queries, misses...)
	queries = append(queries, winners...)
	end, results := b.evaluate(queries, true)
	for k := 0; k < turns; k++ {
		forced := k == 0 || 17 <= k && k <= 22 || 34 <= k && k <= 40
		if (end[k][12] < k+1) != forced {
			t.Errorf("clutch turn %d", k)
		}
	}
	for _, q := range misses {
		if end[q.lo][q.mask] >= q.hi {
			t.Errorf("unexpected finish %v", q)
		}
	}
	for _, q := range winners {
		w, ok := results[q]
		id, keys, d := w.start, w.keys, w.distance
		if end[q.lo][q.mask] < q.hi || !ok || id >= 512 || len(keys) != turns {
			t.Fatalf("missing tape %v", q)
		}
		distance := 0
		for k, a := range keys {
			if k >= q.lo && k < q.hi && q.mask&(1<<(a-'0')) == 0 {
				t.Fatalf("invalid action %v turn %d", q, k)
			}
			distance += id / stride
			id = step(id, int(a-'0'))
			if id == states {
				t.Fatalf("blown engine %v turn %d", q, k)
			}
		}
		if d != distance || d < finish {
			t.Errorf("distance %v got %d, tape gives %d", q, d, distance)
		}
	}
}

func TestLastTurnBlow(t *testing.T) {
	b := prepare()
	blow := query{155, 167, 8}
	clean := query{155, 166, 8}
	queries := []query{blow, clean, blow}
	end, answers := b.evaluate(queries, true)
	without, _ := b.evaluate(queries, false)
	if end != without || end[155][8] != 167 {
		t.Fatal("last turn still earns speed credit")
	}
	if _, ok := answers[blow]; ok {
		t.Fatal("blown engine reported as a survivor")
	}
	if _, ok := answers[clean]; !ok {
		t.Fatal("freeing the final turn permits a survivor")
	}
}

func TestInvalidInput(t *testing.T) {
	for _, line := range []string{"", "0 1", "0 1 2 3", "0 1 2junk", "-1 2 1", "1 1 1", "0 168 1", "0 1 16"} {
		if _, ok := parse(line); ok {
			t.Errorf("accepted %q", line)
		}
	}
}
