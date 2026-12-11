// a2rs oracle generator harness (D-020, S-005).
//
// Development-only. Runs the real Rocksmith2014.NET (MIT, refs/ at b87c9a3)
// on *our* inputs and writes reference outputs:
//   1. SNG oracles: ConvertInstrumental.xmlToSng directly on every oracle XML
//      (nothing mutates the XML in between) — packed binary + %A plaintext.
//   2. Package oracles: PackageBuilder with GenerateDD=false,
//      ApplyImprovements=false, ForcePhraseCreation=false,
//      BuilderVersion="a2rs-oracle", Author="a2rs", SaveDebugFiles=true;
//      accepted only as a fixed point of setupInstrumental (the debug XML
//      must semantically equal the normalised input).
//
// Environment:
//   A2RS_REPO_ROOT  repository root (inputs; repo-root-relative paths)
//   A2RS_OUT        output directory (must NOT be under tests/; CI downloads
//                   the artifact into tests/oracle/)
//
// The generator never writes under tests/.

module GenOracles.Program

open System
open System.IO
open Rocksmith2014.Common
open Rocksmith2014.Conversion
open Rocksmith2014.DD
open Rocksmith2014.DLCProject
open Rocksmith2014.DLCProject.PackageBuilder
open Rocksmith2014.PSARC
open Rocksmith2014.SNG
open Rocksmith2014.XML

let repoRoot =
    match Environment.GetEnvironmentVariable "A2RS_REPO_ROOT" with
    | null | "" -> failwith "A2RS_REPO_ROOT is not set"
    | p -> Path.GetFullPath p

let outRoot =
    match Environment.GetEnvironmentVariable "A2RS_OUT" with
    | null | "" -> failwith "A2RS_OUT is not set"
    | p ->
        let full = Path.GetFullPath p
        if full.Contains $"{Path.DirectorySeparatorChar}tests{Path.DirectorySeparatorChar}" then
            failwithf "A2RS_OUT must not be under tests/ (got %s)" full
        full

let inRepo rel = Path.Combine(repoRoot, rel)

let sngCases =
    [ "fix_instrumental", "tests/fixtures/rsnet/tests/Rocksmith2014.DLCProject.Tests/instrumental.xml"
      "fix_instrumental_capo", "tests/fixtures/rsnet/tests/Rocksmith2014.DLCProject.Tests/instrumental_capo.xml"
      "fix_lead", "tests/fixtures/rsnet/tests/Rocksmith2014.IntegrationTests/project/arr_lead_RS2.xml"
      "fix_bass", "tests/fixtures/rsnet/tests/Rocksmith2014.IntegrationTests/project/arr_bass_RS2.xml"
      "flat_guitar", "tests/oracle/xml/flat_guitar.xml"
      "flat_bass", "tests/oracle/xml/flat_bass.xml"
      "flat_capo2", "tests/oracle/xml/flat_capo2.xml"
      "fix_ms", "tests/oracle/xml/fix_ms.xml" ]

let packageCases = [ "flat_guitar"; "flat_bass"; "flat_capo2" ]

let buildConfig saveDebug =
    { Platforms = [ PC ]
      BuilderVersion = "a2rs-oracle"
      Author = "a2rs"
      AppId = AppId 248750UL
      GenerateDD = false
      ForcePhraseCreation = false
      DDConfig = { PhraseSearchThreshold = None
                   LevelCountGeneration = LevelCountGeneration.Simple }
      ApplyImprovements = false
      SaveDebugFiles = saveDebug
      AudioConversionTask = async { return () }
      IdResetConfig = None
      ProgressReporter = None }

/// LastConversionDateTime is wall-clock by construction (XmlToSng.fs:256)
/// and pre-declared volatile (D-020). Pin it to a fixed sentinel so every
/// oracle byte is deterministic; tests must treat the field as volatile.
let blankTimestamp (sng: SNG) =
    { sng with
        MetaData = { sng.MetaData with LastConversionDateTime = "" } }

let runSngCases () =
    let dir = Path.Combine(outRoot, "sng")
    Directory.CreateDirectory dir |> ignore
    for name, rel in sngCases do
        let xmlPath = inRepo rel
        let xml = InstrumentalArrangement.Load xmlPath
        let sng = ConvertInstrumental.xmlToSng xml |> blankTimestamp
        File.WriteAllText(Path.Combine(dir, name + ".txt"), sprintf "%A" sng)
        (SNG.savePackedFile (Path.Combine(dir, name + ".sng")) PC sng)
        |> Async.RunSynchronously
        printfn "sng: %s (%d beats, %d levels)" name sng.Beats.Length sng.Levels.Length

/// Load → Save → Load → Save normalisation (D-020: compared after parsing).
let canonicalSave (xml: InstrumentalArrangement) =
    let tmp1 = Path.Combine(Path.GetTempPath(), Guid.NewGuid().ToString("N") + ".xml")
    let tmp2 = Path.Combine(Path.GetTempPath(), Guid.NewGuid().ToString("N") + ".xml")
    xml.Save tmp1
    let reloaded = InstrumentalArrangement.Load tmp1
    reloaded.Save tmp2
    let bytes = File.ReadAllBytes tmp2
    File.Delete tmp1
    File.Delete tmp2
    bytes

let runPackageCase (name: string) =
    // Fresh temporary copy per case (D-020: a cached auto_showlights.xml or a
    // stale debug XML must not leak between cases).
    let caseTemp = Path.Combine(Path.GetTempPath(), "a2rs-oracle-" + name)
    if Directory.Exists caseTemp then Directory.Delete(caseTemp, true)
    Directory.CreateDirectory caseTemp |> ignore
    let xmlName = name + ".xml"
    File.Copy(inRepo (sprintf "tests/oracle/xml/%s" xmlName), Path.Combine(caseTemp, xmlName))

    // project.json holds repo-root-relative paths; DLCProject.load resolves
    // them against the project file's directory, so rewrite to absolute paths
    // in the temp copy.
    let projText =
        File.ReadAllText(inRepo (sprintf "tests/oracle/package/%s/project.json" name))
            .Replace("tests/fixtures/generated/", repoRoot + "/tests/fixtures/generated/")
            .Replace("tests/oracle/xml/", caseTemp + "/")
            .Replace("tests/fixtures/rsnet/", repoRoot + "/tests/fixtures/rsnet/")
    let projPath = Path.Combine(caseTemp, "project.json")
    File.WriteAllText(projPath, projText)

    // DLCProject.load returns Task<_> (backgroundTask), unlike buildPackages
    // which returns Async<_>.
    let project = DLCProject.load projPath |> Async.AwaitTask |> Async.RunSynchronously

    let outDir = Path.Combine(caseTemp, "out")
    Directory.CreateDirectory outDir |> ignore
    let target = Path.Combine(outDir, name)
    let _ =
        buildPackages (WithoutPlatformOrExtension target) (buildConfig true) project
        |> Async.RunSynchronously
    let psarcPath = target + "_p.psarc"
    if not (File.Exists psarcPath) then failwithf "case %s: no package was built" name

    // Fixed-point check: the debug XML written by the builder must
    // semantically equal the normalised input (Load -> Save both, D-023 9).
    let debugPath = Path.Combine(caseTemp, name + ".debug.xml")
    if not (File.Exists debugPath) then failwithf "case %s: no debug XML" name
    let inputNorm = canonicalSave (InstrumentalArrangement.Load(Path.Combine(caseTemp, xmlName)))
    let debugNorm = canonicalSave (InstrumentalArrangement.Load debugPath)
    if inputNorm <> debugNorm then
        failwithf "case %s: not a fixed point of setupInstrumental" name

    // Unpack the PC package into the output tree.
    let dest = Path.Combine(outRoot, "package", name)
    if Directory.Exists dest then Directory.Delete(dest, true)
    Directory.CreateDirectory dest |> ignore
    use psarc = PSARC.OpenFile psarcPath
    let entryCount = psarc.Manifest.Length
    // ExtractFiles returns a hot backgroundTask; it MUST be awaited —
    // otherwise extraction races the disposal of the psarc stream and
    // silently drops a run-dependent subset of files.
    psarc.ExtractFiles dest
    |> Async.AwaitTask
    |> Async.RunSynchronously

    // The package's own SNGs carry the same wall-clock field; blank it in
    // place so the extracted oracle tree is deterministic.
    for sngPath in Directory.EnumerateFiles(dest, "*.sng", SearchOption.AllDirectories) do
        let sng = SNG.readPackedFile sngPath PC |> Async.RunSynchronously
        (SNG.savePackedFile sngPath PC (blankTimestamp sng))
        |> Async.RunSynchronously

    printfn "package: %s (%d entries)" name entryCount

[<EntryPoint>]
let main _ =
    Directory.CreateDirectory outRoot |> ignore
    runSngCases ()
    for name in packageCases do
        runPackageCase name
    // MIT licence notice travels with the oracle data.
    File.Copy(inRepo "tests/fixtures/rsnet/LICENSE-Rocksmith2014.NET",
              Path.Combine(outRoot, "LICENSE-Rocksmith2014.NET"))
    printfn "OK: outputs in %s" outRoot
    0
