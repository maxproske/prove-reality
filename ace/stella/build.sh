#!/usr/bin/env bash
# Builds build/sref, the replayer on Stella's core (Stella 7.0c, cloned into ref/stella). Four small patches:
# the RIOT and TIA ask the replayer for the port lines, the replayer may see the CPU's registers, and the
# power-on state is not randomised.
set -euo pipefail
cd "$(dirname "$0")/.."
s=ref/stella; want=c4016ea4891cb0f90979cb35182214af4c1cb4e7
[[ -d $s ]] || git clone -q --depth 1 --branch 7.0c https://github.com/stella-emu/stella $s
[[ $(git -C $s rev-parse HEAD) == "$want" ]]
git -C $s checkout -q -- src
python3 - $s/src <<'PY'
import sys
src = sys.argv[1]
def patch(path, pairs):
    t = open(f"{src}/{path}").read()
    for old, new in pairs:
        assert t.count(old) == 1, (path, old)
        t = t.replace(old, new)
    open(f"{src}/{path}", "w").write(t)
hook = "extern bool ace_on; extern uInt8 ace_swcha(); extern uInt8 ace_swchb(); extern bool ace_inpt(int);\n"
patch("emucore/M6532.cxx", [
    ("uInt8 M6532::peek(uInt16 addr)\n", hook + "uInt8 M6532::peek(uInt16 addr)\n"),
    ("const uInt8 value = (myConsole.leftController().read() << 4) |\n                           myConsole.rightController().read();",
     "const uInt8 value = ace_on ? ace_swcha() : (myConsole.leftController().read() << 4) |\n                           myConsole.rightController().read();"),
    ("return (myOutB | ~myDDRB) & (myConsole.switches().read() | myDDRB);",
     "return (myOutB | ~myDDRB) & ((ace_on ? ace_swchb() : myConsole.switches().read()) | myDDRB);"),
])
patch("emucore/tia/TIA.cxx", [("uInt8 TIA::peek(uInt16 address)\n", hook + "uInt8 TIA::peek(uInt16 address)\n")] + [
    (f"      updateAnalogReadout({i});\n      result = myAnalogReadouts[{i}].inpt(myTimestamp) & 0b10000000;",
     f"      updateAnalogReadout({i});\n      result = ace_on ? (ace_inpt({i}) ? 0x80 : 0) : myAnalogReadouts[{i}].inpt(myTimestamp) & 0b10000000;") for i in range(4)] + [
    ("myInput0.inpt(!myConsole.leftController().read(Controller::DigitalPin::Six))", "myInput0.inpt(ace_on ? !ace_inpt(4) : !myConsole.leftController().read(Controller::DigitalPin::Six))"),
    ("myInput1.inpt(!myConsole.rightController().read(Controller::DigitalPin::Six))", "myInput1.inpt(ace_on ? !ace_inpt(5) : !myConsole.rightController().read(Controller::DigitalPin::Six))"),
])
# the RIOT's power-on state as Gopher2600 has it: timer passing 0 at cycle 1025, so that the first INTIM read returns what it does there, and the PA7 edge flag set until INSTAT is first read
patch("emucore/M6532.cxx", [("  myTimer = mySystem->randGenerator().next() & 0xff;", "  myTimer = 1;"), ("  mySubTimer = 0;\n  myWrappedThisCycle", "  mySubTimer = 1023;\n  myWrappedThisCycle"), ("  myInterruptFlag = 0x00;", "  myInterruptFlag = 0x40;")])
patch("emucore/M6502.hxx", [("  friend class CpuDebug;", "  friend class CpuDebug;\n  friend struct Ace;\n  void aceHalt();")])
open(f"{src}/emucore/M6502.cxx", "a").write("\nvoid M6502::aceHalt() { handleHalt(); }\n")
patch("emucore/M6532.hxx", [("    const uInt8* getRAM() const { return myRAM.data(); }", "    const uInt8* getRAM() const { return myRAM.data(); }\n    friend struct Ace;")])
patch("os/libretro/StellaLIBRETRO.cxx", [("  const FSNode rom(rom_path);", '  settings.setValue("plr.ramrandom", false);\n  settings.setValue("plr.cpurandom", "");\n  settings.setValue("plr.tiarandom", false);\n  settings.setValue("dev.settings", false);\n  const FSNode rom(rom_path);')])
PY
make -C $s/src/os/libretro -j8 > build/stella-build.log 2>&1 || true   # its own last step cannot link: the hooks are in the replayer
link=$(grep -m1 -F -- '-dynamiclib' build/stella-build.log)
cc1=$(grep -m1 -F -- '-c -o../../emucore/M6532.o' build/stella-build.log)
flags=${cc1% -c -o*}; flags=$(sed 's/ -DGIT_VERSION=[^ ]* [^ ]*//' <<< "$flags"); objs=${link#*stella_libretro.dylib}
here=$PWD
(cd $s/src/os/libretro && $flags -Wno-everything -c -o "$here/build/ace_stella.o" "$here/stella/ace.cxx" && c++ -o "$here/build/sref" "$here/build/ace_stella.o" $objs)
echo built build/sref
