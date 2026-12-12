import { Composition } from "remotion";
import { BridgeShort, BRIDGE_FRAMES } from "./videos/bridge/Bridge";
import { RianShort, RIAN_FRAMES } from "./videos/rian/Rian";
import { SerulingShort, SERULING_FRAMES } from "./videos/seruling/Seruling";
import { AyamShort, AYAM_FRAMES } from "./videos/ayam/Ayam";
import { PerahuShort, PERAHU_FRAMES } from "./videos/perahu/Perahu";
import { JendelaShort, JENDELA_FRAMES } from "./videos/jendela/Jendela";
import { SepedaShort, SEPEDA_FRAMES } from "./videos/sepeda/Sepeda";
import { BuTiniShort, BUTINI_FRAMES } from "./videos/butini/BuTini";
import { BuTini0700Short, BUTINI0700_FRAMES } from "./videos/butini0700/BuTini0700";
import { BuTini1230Short, BUTINI1230_FRAMES } from "./videos/butini1230/BuTini1230";
import { BuTini1600Short, BUTINI1600_FRAMES } from "./videos/butini1600/BuTini1600";
import { BuTini1900Short, BUTINI1900_FRAMES } from "./videos/butini1900/BuTini1900";
import { BuTini2200Short, BUTINI2200_FRAMES } from "./videos/butini2200/BuTini2200";
import { Nov30_0700Short, NOV30_0700_FRAMES } from "./videos/nov30_0700/Nov30_0700";
import { Nov30_1230Short, NOV30_1230_FRAMES } from "./videos/nov30_1230/Nov30_1230";
import { Nov30_1600Short, NOV30_1600_FRAMES } from "./videos/nov30_1600/Nov30_1600";
import { Nov30_1900Short, NOV30_1900_FRAMES } from "./videos/nov30_1900/Nov30_1900";
import { Nov30_2200Short, NOV30_2200_FRAMES } from "./videos/nov30_2200/Nov30_2200";
import { Dec01_0700Short, DEC01_0700_FRAMES } from "./videos/dec01_0700/Dec01_0700";
import { Dec01_1230Short, DEC01_1230_FRAMES } from "./videos/dec01_1230/Dec01_1230";
import { Dec01_1600Short, DEC01_1600_FRAMES } from "./videos/dec01_1600/Dec01_1600";
import { Dec01_1900Short, DEC01_1900_FRAMES } from "./videos/dec01_1900/Dec01_1900";
import { Dec01_2200Short, DEC01_2200_FRAMES } from "./videos/dec01_2200/Dec01_2200";
import { SawitBadakShort, SAWIT_BADAK_FRAMES } from "./videos/sawit_badak/SawitBadak";
import { Dec02_0700Short, DEC02_0700_FRAMES } from "./videos/dec02_0700/Dec02_0700";
import { Dec02_1230Short, DEC02_1230_FRAMES } from "./videos/dec02_1230/Dec02_1230";
import { Dec02_1600Short, DEC02_1600_FRAMES } from "./videos/dec02_1600/Dec02_1600";
import { Dec02_1900Short, DEC02_1900_FRAMES } from "./videos/dec02_1900/Dec02_1900";
import { Dec02_2200Short, DEC02_2200_FRAMES } from "./videos/dec02_2200/Dec02_2200";
import { Dec03_0700Short, DEC03_0700_FRAMES } from "./videos/dec03_0700/Dec03_0700";
import { Dec03_1230Short, DEC03_1230_FRAMES } from "./videos/dec03_1230/Dec03_1230";
import { Dec03_1900Short, DEC03_1900_FRAMES } from "./videos/dec03_1900/Dec03_1900";
import { Dec04_0700Short, DEC04_0700_FRAMES } from "./videos/dec04_0700/Dec04_0700";
import { Dec04_1230Short, DEC04_1230_FRAMES } from "./videos/dec04_1230/Dec04_1230";
import { Dec04_1900Short, DEC04_1900_FRAMES } from "./videos/dec04_1900/Dec04_1900";
import { Dec05_0700Short, DEC05_0700_FRAMES } from "./videos/dec05_0700/Dec05_0700";
import { Dec05_1230Short, DEC05_1230_FRAMES } from "./videos/dec05_1230/Dec05_1230";
import { Dec05_1900Short, DEC05_1900_FRAMES } from "./videos/dec05_1900/Dec05_1900";
import { Dec06_0700Short, DEC06_0700_FRAMES } from "./videos/dec06_0700/Dec06_0700";
import { Dec06_1230Short, DEC06_1230_FRAMES } from "./videos/dec06_1230/Dec06_1230";
import { Dec06_1900Short, DEC06_1900_FRAMES } from "./videos/dec06_1900/Dec06_1900";
import { Dec07_0700Short, DEC07_0700_FRAMES } from "./videos/dec07_0700/Dec07_0700";
import { Dec07_1230Short, DEC07_1230_FRAMES } from "./videos/dec07_1230/Dec07_1230";
import { DarnoShort, DARNO_FRAMES } from "./videos/darno/Darno";
import { DarnoShortV2, DARNO_V2_FRAMES } from "./videos/darnov2/DarnoV2";
import { Tes3dBeringinShort, TES3D_BERINGIN_FRAMES } from "./videos/tes3d_beringin/Tes3dBeringin";
import { RibutRobloxShort, RIBUT_ROBLOX_FRAMES } from "./videos/ribut_roblox/RibutRoblox";
import { AngkotRobloxShort, ANGKOT_ROBLOX_FRAMES } from "./videos/angkot_roblox/AngkotRoblox";
import { MataAirShort, MATA_AIR_FRAMES } from "./videos/mata_air/MataAir";
import { Dec10_1900Short, DEC10_1900_FRAMES } from "./videos/dec10_1900/Dec10_1900";
import { Dec11_1230Short, DEC11_1230_FRAMES } from "./videos/dec11_1230/Dec11_1230";
import { Dec11_1900Short, DEC11_1900_FRAMES } from "./videos/dec11_1900/Dec11_1900";
import { Dec12_0700Short, DEC12_0700_FRAMES } from "./videos/dec12_0700/Dec12_0700";
import { Dec12_1230Short, DEC12_1230_FRAMES } from "./videos/dec12_1230/Dec12_1230";
import { Dec12_1900Short, DEC12_1900_FRAMES } from "./videos/dec12_1900/Dec12_1900";
import { FPS } from "./videos/bridge/story";

// ADAPTATION (repo merge 2026-11-24): the repo's Bridge.tsx exports
// BridgeShort / BRIDGE_FRAMES (= TOTAL, 2025 frames), not the starter's
// Bridge / DURATION_FRAMES. This file is project glue, not repo code.
export function RemotionRoot() {
  return (
    <>
    <Composition
      id="BridgeShort"
      component={BridgeShort}
      durationInFrames={BRIDGE_FRAMES}
      fps={FPS}
      width={1080}
      height={1920}
    />
    <Composition
      id="RianShort"
      component={RianShort}
      durationInFrames={RIAN_FRAMES}
      fps={FPS}
      width={1080}
      height={1920}
    />
    <Composition
      id="SerulingShort"
      component={SerulingShort}
      durationInFrames={SERULING_FRAMES}
      fps={FPS}
      width={1080}
      height={1920}
    />
    <Composition
      id="AyamShort"
      component={AyamShort}
      durationInFrames={AYAM_FRAMES}
      fps={FPS}
      width={1080}
      height={1920}
    />
    <Composition
      id="PerahuShort"
      component={PerahuShort}
      durationInFrames={PERAHU_FRAMES}
      fps={FPS}
      width={1080}
      height={1920}
    />
    <Composition
      id="JendelaShort"
      component={JendelaShort}
      durationInFrames={JENDELA_FRAMES}
      fps={FPS}
      width={1080}
      height={1920}
    />
    <Composition
      id="SepedaShort"
      component={SepedaShort}
      durationInFrames={SEPEDA_FRAMES}
      fps={FPS}
      width={1080}
      height={1920}
    />
    <Composition
      id="BuTiniShort"
      component={BuTiniShort}
      durationInFrames={BUTINI_FRAMES}
      fps={FPS}
      width={1080}
      height={1920}
    />
    <Composition
      id="BuTini0700Short"
      component={BuTini0700Short}
      durationInFrames={BUTINI0700_FRAMES}
      fps={FPS}
      width={1080}
      height={1920}
    />
    <Composition
      id="BuTini1230Short"
      component={BuTini1230Short}
      durationInFrames={BUTINI1230_FRAMES}
      fps={FPS}
      width={1080}
      height={1920}
    />
    <Composition
      id="BuTini1600Short"
      component={BuTini1600Short}
      durationInFrames={BUTINI1600_FRAMES}
      fps={FPS}
      width={1080}
      height={1920}
    />
    <Composition
      id="BuTini1900Short"
      component={BuTini1900Short}
      durationInFrames={BUTINI1900_FRAMES}
      fps={FPS}
      width={1080}
      height={1920}
    />
    <Composition
      id="BuTini2200Short"
      component={BuTini2200Short}
      durationInFrames={BUTINI2200_FRAMES}
      fps={FPS}
      width={1080}
      height={1920}
    />
    <Composition
      id="Nov300700Short"
      component={Nov30_0700Short}
      durationInFrames={NOV30_0700_FRAMES}
      fps={FPS}
      width={1080}
      height={1920}
    />
    <Composition
      id="Nov301230Short"
      component={Nov30_1230Short}
      durationInFrames={NOV30_1230_FRAMES}
      fps={FPS}
      width={1080}
      height={1920}
    />
    <Composition
      id="Nov301600Short"
      component={Nov30_1600Short}
      durationInFrames={NOV30_1600_FRAMES}
      fps={FPS}
      width={1080}
      height={1920}
    />
    <Composition
      id="Nov301900Short"
      component={Nov30_1900Short}
      durationInFrames={NOV30_1900_FRAMES}
      fps={FPS}
      width={1080}
      height={1920}
    />
    <Composition
      id="Nov302200Short"
      component={Nov30_2200Short}
      durationInFrames={NOV30_2200_FRAMES}
      fps={FPS}
      width={1080}
      height={1920}
    />
    <Composition
      id="Dec010700Short"
      component={Dec01_0700Short}
      durationInFrames={DEC01_0700_FRAMES}
      fps={FPS}
      width={1080}
      height={1920}
    />
    <Composition
      id="Dec011230Short"
      component={Dec01_1230Short}
      durationInFrames={DEC01_1230_FRAMES}
      fps={FPS}
      width={1080}
      height={1920}
    />
    <Composition
      id="Dec011600Short"
      component={Dec01_1600Short}
      durationInFrames={DEC01_1600_FRAMES}
      fps={FPS}
      width={1080}
      height={1920}
    />
    <Composition
      id="Dec011900Short"
      component={Dec01_1900Short}
      durationInFrames={DEC01_1900_FRAMES}
      fps={FPS}
      width={1080}
      height={1920}
    />
    <Composition
      id="Dec012200Short"
      component={Dec01_2200Short}
      durationInFrames={DEC01_2200_FRAMES}
      fps={FPS}
      width={1080}
      height={1920}
    />
    <Composition
      id="SawitBadakShort"
      component={SawitBadakShort}
      durationInFrames={SAWIT_BADAK_FRAMES}
      fps={FPS}
      width={1080}
      height={1920}
    />
    <Composition
      id="Dec020700Short"
      component={Dec02_0700Short}
      durationInFrames={DEC02_0700_FRAMES}
      fps={FPS}
      width={1080}
      height={1920}
    />
    <Composition
      id="Dec021230Short"
      component={Dec02_1230Short}
      durationInFrames={DEC02_1230_FRAMES}
      fps={FPS}
      width={1080}
      height={1920}
    />
    <Composition
      id="Dec021600Short"
      component={Dec02_1600Short}
      durationInFrames={DEC02_1600_FRAMES}
      fps={FPS}
      width={1080}
      height={1920}
    />
    <Composition
      id="Dec021900Short"
      component={Dec02_1900Short}
      durationInFrames={DEC02_1900_FRAMES}
      fps={FPS}
      width={1080}
      height={1920}
    />
    <Composition
      id="Dec022200Short"
      component={Dec02_2200Short}
      durationInFrames={DEC02_2200_FRAMES}
      fps={FPS}
      width={1080}
      height={1920}
    />
    <Composition
      id="Dec030700Short"
      component={Dec03_0700Short}
      durationInFrames={DEC03_0700_FRAMES}
      fps={FPS}
      width={1080}
      height={1920}
    />
    <Composition
      id="Dec031230Short"
      component={Dec03_1230Short}
      durationInFrames={DEC03_1230_FRAMES}
      fps={FPS}
      width={1080}
      height={1920}
    />
    <Composition
      id="Dec031900Short"
      component={Dec03_1900Short}
      durationInFrames={DEC03_1900_FRAMES}
      fps={FPS}
      width={1080}
      height={1920}
    />
    <Composition
      id="Dec040700Short"
      component={Dec04_0700Short}
      durationInFrames={DEC04_0700_FRAMES}
      fps={FPS}
      width={1080}
      height={1920}
    />
    <Composition
      id="Dec041230Short"
      component={Dec04_1230Short}
      durationInFrames={DEC04_1230_FRAMES}
      fps={FPS}
      width={1080}
      height={1920}
    />
    <Composition
      id="Dec041900Short"
      component={Dec04_1900Short}
      durationInFrames={DEC04_1900_FRAMES}
      fps={FPS}
      width={1080}
      height={1920}
    />
    <Composition
      id="Dec050700Short"
      component={Dec05_0700Short}
      durationInFrames={DEC05_0700_FRAMES}
      fps={FPS}
      width={1080}
      height={1920}
    />
    <Composition
      id="Dec051230Short"
      component={Dec05_1230Short}
      durationInFrames={DEC05_1230_FRAMES}
      fps={FPS}
      width={1080}
      height={1920}
    />
    <Composition
      id="Dec051900Short"
      component={Dec05_1900Short}
      durationInFrames={DEC05_1900_FRAMES}
      fps={FPS}
      width={1080}
      height={1920}
    />
    <Composition
      id="Dec060700Short"
      component={Dec06_0700Short}
      durationInFrames={DEC06_0700_FRAMES}
      fps={FPS}
      width={1080}
      height={1920}
    />
    <Composition
      id="Dec061230Short"
      component={Dec06_1230Short}
      durationInFrames={DEC06_1230_FRAMES}
      fps={FPS}
      width={1080}
      height={1920}
    />
    <Composition
      id="Dec061900Short"
      component={Dec06_1900Short}
      durationInFrames={DEC06_1900_FRAMES}
      fps={FPS}
      width={1080}
      height={1920}
    />
    <Composition
      id="Dec070700Short"
      component={Dec07_0700Short}
      durationInFrames={DEC07_0700_FRAMES}
      fps={FPS}
      width={1080}
      height={1920}
    />
    <Composition
      id="Dec071230Short"
      component={Dec07_1230Short}
      durationInFrames={DEC07_1230_FRAMES}
      fps={FPS}
      width={1080}
      height={1920}
    />
    <Composition
      id="DarnoShort"
      component={DarnoShort}
      durationInFrames={DARNO_FRAMES}
      fps={FPS}
      width={1080}
      height={1920}
    />
    <Composition
      id="DarnoShortV2"
      component={DarnoShortV2}
      durationInFrames={DARNO_V2_FRAMES}
      fps={FPS}
      width={1080}
      height={1920}
    />
    <Composition
      id="Tes3dBeringinShort"
      component={Tes3dBeringinShort}
      durationInFrames={TES3D_BERINGIN_FRAMES}
      fps={FPS}
      width={1080}
      height={1920}
    />
    <Composition
      id="RibutRobloxShort"
      component={RibutRobloxShort}
      durationInFrames={RIBUT_ROBLOX_FRAMES}
      fps={FPS}
      width={1080}
      height={1920}
    />
    <Composition
      id="AngkotRobloxShort"
      component={AngkotRobloxShort}
      durationInFrames={ANGKOT_ROBLOX_FRAMES}
      fps={FPS}
      width={1080}
      height={1920}
    />
    <Composition
      id="MataAirShort"
      component={MataAirShort}
      durationInFrames={MATA_AIR_FRAMES}
      fps={FPS}
      width={1080}
      height={1920}
    />
    <Composition
      id="Dec101900Short"
      component={Dec10_1900Short}
      durationInFrames={DEC10_1900_FRAMES}
      fps={FPS}
      width={1080}
      height={1920}
    />
    <Composition
      id="Dec111230Short"
      component={Dec11_1230Short}
      durationInFrames={DEC11_1230_FRAMES}
      fps={FPS}
      width={1080}
      height={1920}
    />
    <Composition
      id="Dec111900Short"
      component={Dec11_1900Short}
      durationInFrames={DEC11_1900_FRAMES}
      fps={FPS}
      width={1080}
      height={1920}
    />
    <Composition
      id="Dec120700Short"
      component={Dec12_0700Short}
      durationInFrames={DEC12_0700_FRAMES}
      fps={FPS}
      width={1080}
      height={1920}
    />
    <Composition
      id="Dec121230Short"
      component={Dec12_1230Short}
      durationInFrames={DEC12_1230_FRAMES}
      fps={FPS}
      width={1080}
      height={1920}
    />
    <Composition
      id="Dec121900Short"
      component={Dec12_1900Short}
      durationInFrames={DEC12_1900_FRAMES}
      fps={FPS}
      width={1080}
      height={1920}
    />
  </>
);
}
