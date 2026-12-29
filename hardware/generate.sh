#!/usr/bin/env bash
# Run once in a disposable checkout, then build normally.
set -euo pipefail
cd "$(dirname "$0")/.."
modules=(Pla Tia Ready Fetch Timer Startup Graphics Luma Ball Divider Blank Motion Positioning Provenance Capture StripTime DotStore Glass Continuous Alignment Overlay Spacing SpacingMove Retention Contact Install Tint Back Paint Overlap Phase DotWidth Point BallCount BallClock Ctrl Sync After Ports Colour Swatch Clear Previous WsStore WsEdge ClockPad BoardSync BoardContact NextPc EntryFetch Composite ReceiverLock StripBoard StripSelect ClockRun Filter Missile Playfield PfStore FreeClock GatedClock ResetHold PhaseLock StartupBus IoSelect RiotPair ResetVector ResetStart Readout FieldWrite StartupLock RasterLock WriteStream Palette Held Horizontal StartupMatch Acquisition ColdRun Pads)

modules+=(VerticalFlow VerticalSync VerticalMargins TopPalette)
modules+=(Deflection Coupling Refine Processor Sweep Transmitter)
modules+=(SocketBus MemoryBoard Untimed Wsync Release Erase)
modules+=(PlayerStrip Spectrum Carrier Calibration)
modules+=(PortHold ColourAccess FieldAccess PaintHistory PaintFlow PaintSupply)
modules+=(PlayerGuard PlayerConfig PlayerSources PlayerSerial PlayerSpacing PlayerClear)
modules+=(PlayerPrefix RasterCircuit RasterCommands StartupPad ReadDirection BranchPad ChipPad LoopControl FetchCycle FetchWait MissileCells FieldColumns)
modules+=(RasterHistory RasterEntry Opponents DisplayAccess DisplayCells BallShape VideoMixer DigitCircuit)
modules+=(BallReset BallMotion BallWheel BallRelays BallCircuit HeldInstruction ScanSpan HeldFetch LastSeed)
modules+=(BallWrites BallStorage BallPath BallHistory BallEnable RegisterNet PadNet)
modules+=(BallLaunch BallLaunchCycle BallBefore BallPass Ball387 BallPassHit BallSeedTiming)
modules+=(BallCarry BallCompare BallHmbl BallLows BallWave BallBus BallAny BallEarly)
modules+=(BallRaster BallLoad BallScans BallPrior BallWarm BallSeed)
modules+=(CpuConduction CpuSilicon CpuStages CpuBoundary CpuIndex CpuZero CpuStoreClock CpuStore CpuCursor CpuFirstClock CpuFirst CpuEntry CpuVectorClock CpuVectorHead CpuVector CpuAperture CpuReset FirstPower ResetSteps CpuHold ResetBoard CpuRead)
modules+=(CpuLoopCells CpuLoopAlu CpuLoopFlag CpuLoopLatch CpuLoopState CpuLoopIssue CpuLoopHalt CpuLoopStay)
modules+=(CpuLoopFetch CpuLoopWake CpuLoopStep CpuLoopTake CpuLoopExit CpuLoopWalk)
modules+=(FrameCuts FrameSteps FramePins TimerWrites ReceiverEvent FrameRam StripRank StripPins StripLive)
modules+=(TiaNetwork TiaFets TiaContacts TiaCircuit TiaScan TiaTopology TiaDrain TiaDC)
modules+=(TiaLevels TiaFeedback TiaStorage TiaSites)
modules+=(TiaFormula TiaEquations TiaRows TiaReduction TiaPropagation)
modules+=(TiaOrder TiaRanks TiaSolve TiaPrior TiaRealization TiaSocket TiaTrigger)
modules+=(TiaAcyclic TiaAudio TiaOverlap TiaFlow TiaRebase TiaExternal TiaTotal)
modules+=(TiaPrefix TiaAudioPulses TiaExtend TiaHistory TiaBoard)
modules+=(TiaClock BoardNet ColdPins ColdEdges ColdOrigin)
modules+=(OverflowPins OverflowNet OverflowWalk OverflowGate OverflowLaw Supply EnginePower ReleaseLatch ReleaseClock ReleaseBoard ReleaseHistory EarlyInputs ResetOpening ResetIdle EarlyLaunch)
modules+=(EngineBneBoard EngineBneFixed EngineBneFold EngineBneMatch)
modules+=(EngineBneRun EngineBneSeed EngineBneStart)
modules+=(LocalSignal CableRead ReleaseScreen OneClock ResetFrame)
modules+=(OscillatorPhase OscillatorAlignment OscillatorLimit)
modules+=(InputPins InputBank InputCell InputCharge InputCone InputPhase InputGate InputLinks InputKeeper InputShift InputStep)
modules+=(InputBoard InputObservations InputReadings InputStrips InputPower InputLimit)
modules+=(SocketCells BoardEdge BoardInput BoardOutput BoardSocket BoardTiming BoardCausal BoardPorts)
modules+=(BoardExamples SocketExamples PrechargeExamples PrechargePhase)
modules+=(KeeperCore KeeperStudy KeeperOld KeeperPrior PrechargeLoads KeeperAcquire)
modules+=(FilterMargin FilterProbe FilterViewer FilterExamples FilterBroadcast)
modules+=(VoltageSignal VoltageFrame VoltageObserve VoltageBroadcast)
modules+=(ReceiverRange ReceiverTrim RaceResult Broadcast)
modules+=(CableNoise)
modules+=(CableReferences)
modules+=(ReadStall)
modules+=(AluBuild AluCheck AluCold AluControl AluDecode AluFree)
modules+=(AluLaunch AluMount AluRoute AluRows AluRunning AluScope)
modules+=(AluStage CpuAStores CpuAccumulator CpuAfter CpuAuto CpuBias)
modules+=(CpuBits CpuBoard CpuBoot CpuBound CpuBuffers CpuCandidate)
modules+=(CpuCase CpuClosure CpuColdHigh CpuColdLow CpuCommands CpuDecimal)
modules+=(CpuDecimalGate CpuDecimalStart CpuDecision CpuDrive CpuDynamic CpuExtend)
modules+=(CpuFinishLow CpuFinite CpuFlood CpuFollow CpuFrontier CpuGrant)
modules+=(CpuHarness CpuHigh CpuHighEdge CpuHighPlain CpuHighStart CpuHighWindow)
modules+=(CpuHints CpuHorizon CpuIndices CpuInduction CpuInputs CpuKeeperTest)
modules+=(CpuLane CpuLatePrefix CpuLow CpuLowCore CpuLowPlain CpuLowPlan)
modules+=(CpuLowStart CpuMask CpuMaskCore CpuMonotone CpuMounted CpuNeutral)
modules+=(CpuOriginal CpuOrigins CpuOutside CpuOverlap CpuPadControls CpuPadPhase)
modules+=(CpuPadRun CpuPadSettle CpuPadSource CpuPadStart CpuPadVideo CpuPair)
modules+=(CpuParts CpuPilot CpuPlates CpuPout CpuPoutAlign CpuPoutClear)
modules+=(CpuPoutClock CpuPoutCycle CpuPoutGate CpuPoutHigh CpuPoutIR CpuPoutOrigin)
modules+=(CpuPoutRun CpuPoutSeed CpuPoutStart CpuPoutTiming CpuPreHigh CpuPreLow)
modules+=(CpuPredicted CpuPrefix CpuPrime CpuProbe CpuProgress CpuRank)
modules+=(CpuReadyRead CpuRecovery CpuRequest CpuResetLine CpuResolve CpuRestart)
modules+=(CpuRise CpuSafety CpuSchedule CpuSeparated CpuSheet CpuSlice)
modules+=(CpuStatic CpuStream CpuStroke CpuSupply CpuTick CpuTransfer)
modules+=(CpuTrialLaw CpuTrialPrefix CpuTrusted CpuUnmask CpuWarmHigh CpuWarmLow)
modules+=(CpuWindow DataBoundary DataClock DataFeed DataGate DataInput)
modules+=(DataLive DataOrder DataPins DataRows DataSocket FinishLaw)
modules+=(FinishScreen ScreenAgreement ScreenIdentity ScreenLane ScreenRows ScreenSignal ScreenTest)
modules+=(FinishHistory FinishPicture FinishStep FinishTrace FinishTurn FinishVisits)
modules+=(RealTime ChargePath ChargeEnergy ChargeFlow ChargeWindow)
modules+=(ChargeLane ChargeLayout ChargeSense ChargeCircuit)
modules+=(RealRoot ChargeBench ChargeProfiles ChargeFixture ChargeReturn ChargeWitness)
modules+=(ChargeAge ChargePair ChargeThreshold ChargeControl ChargeExperiment ChargeTolerance)
modules+=(TubeGrid TubePins TubeEvent TubeContrast TubeReader TubePicture)
modules+=(RealMotion RealArea BeamMotion BeamEnergy BeamGun BeamYoke)
modules+=(BeamArc BeamDrift BeamAim BeamDirection BeamMiss BeamFocus)
modules+=(BeamBend BeamExample BeamDuration BeamTube BeamWindow BeamScan)
modules+=(TubeLab BeamCurrent BeamDose BeamExposure BeamMeter BeamBudget BeamReport)
modules+=(BeamStability BeamSpeed BeamOrder BeamArrival)
modules+=(GlowDecay GlowState GlowClock GlowSum GlowResponse GlowLight GlowFrame)
modules+=(GlowDot GlowDecode GlowReport GlowRead)
modules+=(PhotoSignal PhotoThreshold PhotoBench PhotoRead PhotoAudit PhotoRule)
modules+=(TypeDistance TypeProbe)
modules+=(PriceClock PriceImage PriceGlare SplitLight SplitFilm)
modules+=(GlareCone GlareSpot GlareScene GlareRead GlarePhoto CheapScreen)
modules+=(PhotoPack ShutterCurve ShutterPass ShutterOrder ShutterMask)
modules+=(ShutterStrip ShutterStrokes ShutterTest ShutterFilm ShutterAcross)
modules+=(ShutterRoll ShutterSpeed ShutterReport)
modules+=(RealReciprocal PupilGeometry PupilRadius PupilDisk PupilAxis PupilBounds)
modules+=(PupilMotion PupilSpot PupilFlux PupilLight PupilRoom)
modules+=(PupilFrame PupilCount PupilDetector PupilRead PupilReport)
modules+=(PhotonLaw PhotonMean PhotonPair PhotonOdds PhotonTest PhotonRate PhotonDecimal)
modules+=(PhotonBuckets PhotonBand PhotonScale PhotonVote PhotonImage PhotonDistance PhotonSource)
modules+=(PhotonArray PhotonExact PhotonNoise PhotonJoint PhotonFinite PhotonRain PhotonSharp)
modules+=(PhotonSky PhotonFilm PhotonReport)
modules+=(RealParameter RealPi AiryDisk AiryMotion AiryParts AiryPolynomial AiryBounds)
modules+=(AirySigns AirySlope AiryNull AiryWave AirySight AiryAngles AiryLimit AiryDistance)
modules+=(AiryOrbit AiryBench AiryGrid AiryBeam AiryEdge AiryReport)
modules+=(ChargeBoundary ChargeSearch ChargePatterns ChargeColumns ChargeBlock)
modules+=(RotateCarry RotateBus RotateOutput RotateFlag RotateSequence RotateMemory)
modules+=(ChargeHeat ChargeSpread ChargeWork)
modules+=(ClutchSet ClutchFlag ClutchContact ClutchGear ClutchStock ClutchCost)
modules+=(ClutchHeat ClutchReport ClutchPrice)
modules+=(WatchMetric WatchPath WatchLimit WatchBoost WatchRace WatchCone WatchVector)
modules+=(WatchLight WatchApproach WatchFlyby WatchSignal WatchTiming WatchEcho WatchDark)
modules+=(WatchOrder WatchGlass WatchFloor WatchReport)
modules+=(HoleOrbit HoleLap HoleScale HoleGeo HoleWell HoleSupport)
modules+=(HoleTower HoleRay HoleLink HoleGlass HoleReport)
modules+=(KerrPair KerrLoad OldLight OldGlass SkyFinish)
modules+=(BorrowSolve BorrowOrbit BorrowLoad BorrowEdge BorrowFloor BorrowInverse)
modules+=(BorrowRay BorrowFlash BorrowReport)
modules+=(SoundGates SoundVolume SoundStrobe SoundMeter SoundLoad SoundRC SoundCap)
modules+=(SoundSeries SoundSense SoundPickup SoundBoard SoundReport SoundDuet)
modules+=(SoundPower SoundEnergy SoundTally SoundFilm SoundPrice)
modules+=(PocketRam PocketBus PocketRun PocketRead PocketBook PocketBoard PocketColumn PocketTurns)
modules+=(PocketImage PocketBlock0 PocketBlock1 PocketBlock2 PocketBlock3 PocketBlock4 PocketBlock5 PocketBlock6)
modules+=(PocketAudit PocketVerdict)
modules+=(PocketBoot)
modules+=(PocketPoster PocketPaint PocketTap PocketShow PocketReceipt)
modules+=(RayOne RayMask RayPeak RayHit RayTicket RayRate RayRepeat RayAge)
modules+=(RayLimit RayBurst RaySpectrum RayCurve RayChange RayReport)
modules+=(RaySweep RayDates RayLifetime TwinRun TwinCrop TwinReport)
modules+=(CellMotion CellPeak CellError CellGate CellRoot CellFork)
modules+=(CellTrip CellCharge CellReport)
modules+=(PrismLight PrismImage PrismPhoto PrismReport CoastRun CoastReport CoastLight)
modules+=(CoastWindow CoastRest CoastStay CoastFuture CoastForever CoastOdds CoastCost)
modules+=(ChargeLimit ChargeLimitPeak ChargeLimitNoise ChargeLimitSafe CoastPulse)
modules+=(CoastHands LightSpotSum LightSpotGuide LightSpotRead LightSpotReport)
modules+=(FibreSites FibreMeasure FibreRoute FibreFloor FibreLower FibreLevel FibreRead FibreMatch FibreReport)
modules+=(BridgeSky BridgeWindow BridgeProjection BridgeLens BridgeDelay BridgeFlux BridgeCounts BridgeReport)
modules+=(HighCold HighWarm IdbDriver IdbEdge IdbGate IdbLow)
modules+=(IdbMachine IdbRun IdbSeed IdbStages IdbTiming IdbTransfer)
modules+=(LowProbe LowQuiet ReadyClock ReadyFirst ReadySampler RunFlags)
modules+=(RunQuiet RunShort RunStatus TiaDelay TiaFeed TiaPhase)
modules+=(TiaPins TiaVisible)

for module in "${modules[@]}"; do
    if [[ -e proofs/$module.antt ]] || grep -qx "pub mod $module" proofs/Lib.antt; then
        echo "Use a clean checkout. Found $module" >&2
        exit 1
    fi
done
temp=$(mktemp -d)
trap 'rm -rf "$temp"' EXIT
uv run --no-project python -B tools/pocket/proof.py "$temp"
uv run --no-project python tools/branch-pla.py "$1" >"$temp/Pla.antt"
uv run --no-project python tools/reset-vector.py "$1" >"$temp/ResetVector.antt"
uv run --no-project python tools/reset-start.py "$1" >"$temp/ResetStart.antt"
uv run --no-project python tools/clock-pad.py "$1" >"$temp/ClockPad.antt"
uv run --no-project python tools/next-pc.py "$1" >"$temp/NextPc.antt"
uv run --no-project python tools/cpu-ready.py "$1" >"$temp/Ready.antt"
uv run --no-project python tools/make-union.py "$temp"
uv run --no-project python tools/cpu-cells.py "$1" --output "$temp" \
    --network "$temp/net.txt" --bne hardware/engine/bne.json hardware/engine/delta.json
uv run --no-project python -B tools/cpu-high.py "$temp/net.txt" >"$temp/CpuHigh.antt"
uv run --no-project python -B tools/cpu-low.py "$temp/net.txt" >"$temp/CpuLow.antt"
uv run --no-project python -B tools/cpu-indices.py "$temp/net.txt" >"$temp/CpuIndices.antt"
uv run --no-project python -B tools/cpu-phase.py "$temp/net.txt" cold >"$temp/HighCold.antt"
uv run --no-project python -B tools/cpu-phase.py "$temp/net.txt" warm >"$temp/HighWarm.antt"
uv run --no-project python -B tools/cpu-start.py "$temp/net.txt" probe >"$temp/LowProbe.antt"
uv run --no-project python -B tools/cpu-start.py "$temp/net.txt" quiet >"$temp/LowQuiet.antt"
uv run --no-project python -B tools/cpu-mask.py "$temp/net.txt" >"$temp/CpuMask.antt"
uv run --no-project python -B tools/cpu-running.py "$temp/net.txt" short >"$temp/RunShort.antt"
uv run --no-project python -B tools/cpu-running.py "$temp/net.txt" quiet >"$temp/RunQuiet.antt"
uv run --no-project python -B tools/cpu-running.py "$temp/net.txt" status >"$temp/RunStatus.antt"
uv run --no-project python -B tools/cpu-running.py "$temp/net.txt" flags >"$temp/RunFlags.antt"
uv run --no-project python tools/tia-timing.py "$2" >"$temp/Tia.antt"
uv run --no-project python tools/graphics.py "$2" >"$temp/Graphics.antt"
uv run --no-project python tools/terminals.py "$2" >"$temp/TiaNetwork.antt"
uv run --no-project python tools/tia-fets.py "$2" >"$temp/TiaFets.antt"
uv run --no-project python tools/tia-storage.py "$2" >"$temp/TiaSites.antt"
uv run --no-project python tools/tia-constructor.py "$2" "$temp"
uv run --no-project python tools/terminals.py "$2" registers >"$temp/RegisterNet.antt"
uv run --no-project python tools/terminals.py "$2" ports >"$temp/PadNet.antt"
uv run --no-project python tools/pads.py "$2" >"$temp/Pads.antt"
for module in "${modules[@]}"; do
    if [[ ! -f "$temp/$module.antt" ]]; then
        cp "hardware/$module.antt" "$temp/"
    fi
done
uv run --no-project python tools/share-cpu.py "$temp"
uv run --no-project python tools/engine-prior.py
uv run --no-project python -B tools/instructions/proofs.py "$temp/net.txt" cards.txt
cp "$temp"/*.antt proofs/
sd -F 'pub mod Runs' "$(printf 'pub mod %s\n' "${modules[@]}" Runs)" proofs/Lib.antt
