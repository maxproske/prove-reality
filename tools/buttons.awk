# Game 1, player 2. Pictures and turns start at zero. By default turn 0 is picture 190.
# For the fault replays, move Reset earlier and wait whole eight-turn cycles
# in neutral so the driving inputs keep their phase.
BEGIN {
    printf "RAM"
    for (i = 0; i < 128; i++) printf " 00"
    print "\nREG 00 00 00 FF"
    for (p = 0; p < 540 + 2 * delay; p++) {
        t = int(p / 2) - 95 - 8 * int(delay / 8)
        left = (p >= 40 && t < 0) || t == 10 || t == 30 || t == 55 || \
               t == 86 || t == 95 || t == 108 || t == 117 || t >= 144
        gas = t >= -3 && t < 145
        print (left ? "FB" : "FF"), "FF", (p == 30 - 2 * (delay % 8) ? "FE" : "FF"), "80", (gas ? "00" : "80")
    }
}
