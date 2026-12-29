// Run the diagnostic alone in the perfect6502 CPU switch model.
// It uses no mirrors, stack or reads from peripherals for its result.
// Stop on the first fetch of the report. Write all 128 RAM bytes to stdout.
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "perfect6502.h"

int main(int argc, char **argv) {
    if (argc != 2) return 2;
    FILE *rom = fopen(argv[1], "rb");
    if (!rom) return 2;
    if (fread(memory + 0xf800, 1, 2048, rom) != 2048 || fgetc(rom) != EOF || ferror(rom)) return 2;
    fclose(rom);
    memset(memory + 128, 0xa5, 128);
    void *cpu = initAndResetChip();
    for (unsigned count = 1; count <= 4000000; count++) {
        step(cpu);
        step(cpu);
        unsigned addr = readAddressBus(cpu);
        if (addr == 0xfb00 && readRW(cpu)) {
            destroyChip(cpu);
            fprintf(stderr, "fetch at $fb00 after %u clocks including reset and fetch\n", count);
            return fwrite(memory + 128, 1, 128, stdout) == 128 ? 0 : 2;
        }
    }
    fprintf(stderr, "no report\n");
    destroyChip(cpu);
    return 1;
}
