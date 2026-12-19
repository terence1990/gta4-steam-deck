# GTA IV script mods on Steam Deck (Proton + .NET 4.0 + ScriptHookDotNet)

How to get **Grand Theft Auto IV (Steam, Complete Edition)** on a Steam Deck to the
point where **FusionFix** and **ScriptHookDotNet** script mods load and run under
Proton: the Proton version, the Rockstar launcher hang, real .NET 4.0 instead of
Wine Mono, launch options, and one small patch for a FusionFix popup that blocks
the game under Wine.

This is a write-up of one working setup, not an official guide. Nothing here comes
from the authors of the game or any mod. No game or mod files are included in this
repo, only instructions and one small script you run on your own copy of a file.

## Status

On the Deck it was developed on, the game starts and plays with FusionFix, and
ScriptHookDotNet loads and runs .NET script mods (a large pack of 29 scripts
loaded and ran). It has been played briefly, not thoroughly tested, and your setup
may differ. Individual script mods can still fail, see *Script mod compatibility*.

### Tested with

| Part | Version |
|---|---|
| Hardware / OS | Steam Deck, SteamOS (Desktop Mode used for setup) |
| Game | GTA IV Complete Edition, Steam, **1.2.0.59** |
| Proton | **GE-Proton11-3** (Experimental needed once, see step 3) |
| .NET | 4.0 via Protontricks (`dotnet40`) |
| FusionFix | 5.1.2.0 |
| ScriptHook | 0.5.1 + `aCompleteEditionHook.asi` |
| ScriptHookDotNet | 1.7.1.8 |

## What you need

- GTA IV (Steam) installed on the Deck. The Complete Edition needs the Rockstar
  Games Launcher; you sign in to it yourself.
- FusionFix, ScriptHook (+ Complete Edition hook) and ScriptHookDotNet. Follow each
  project's own download page and licence. Some script mods ask for a specific
  ScriptHookDotNet build, so check the mod's requirements first.
- Protontricks and ProtonUp-Qt (both in the Discover store), or any other way to
  install a custom Proton and run winetricks against the game's prefix.
- Python 3 for the one patch script (on a computer, or on the Deck).
- SSH is handy but optional. If you use it: `sudo systemctl enable --now sshd`.

Game folder used below (internal storage):

    ~/.local/share/Steam/steamapps/common/Grand Theft Auto IV/GTAIV/

Prefix: `~/.local/share/Steam/steamapps/compatdata/12210/pfx`

## Setup

### 1. Install GE-Proton11-3

In ProtonUp-Qt install **GE-Proton11-3**, then restart Steam so it appears in the
compatibility list. This specific version is the one a community guide
([r/GrandTheftAutoV, GTA IV on Deck](https://www.reddit.com/r/GrandTheftAutoV/comments/1l0i60b/))
and this write-up both succeeded with. My earlier `dotnet48` attempts on Proton 11.0
and GE-Proton11-19 failed, but I found the stand-in registry key (step 5) only
afterwards and did not retest those builds, so I can't say 11-3 is strictly required.

### 2. Start from a fresh prefix

If the game has never been run you can skip this. Otherwise first back up your
saves, then move the old prefix away (don't delete it yet):

    cp -a ".../compatdata/12210/pfx/drive_c/users/steamuser/Documents/Rockstar Games" ~/gtaiv_saves_backup
    mv ~/.local/share/Steam/steamapps/compatdata/12210 ~/compatdata_12210_old

Set GTA IV > Properties > Compatibility > force **GE-Proton11-3**.

### 3. Let the Rockstar launcher install (the hang)

Launch the game once. The Rockstar Games Launcher installer ran in seconds for me
under Proton Experimental, but **hung on "preparing to install" under GE-Proton11-3
and Proton 11.0.** A healthy install takes a few seconds, so a hang is obvious.

What worked: stop the game from Steam, switch the compatibility tool to
**Proton Experimental**, launch, let the launcher install, sign in to Rockstar,
reach the main menu, close the game, then **switch back to GE-Proton11-3**.
(If the stuck installer process won't die when you press Stop, kill the
`Rockstar-Games-Launcher.exe /s /t` process.)

### 4. Install the mod loaders into the game folder

Copy into the game folder, following each project's instructions:

1. FusionFix (brings the ASI loader `dinput8.dll`, `d3d9.dll`, `plugins/`).
2. ScriptHook (`ScriptHook.dll`) with its Complete Edition hook
   (`aCompleteEditionHook.asi`) and ScriptHookDotNet (`ScriptHookDotNet.asi`).
3. Create a `scripts/` folder. Script mods go here as `*.net.dll` (or `.cs`/`.vb`).

### 5. Install .NET 4.0 and the C++ runtimes with Protontricks

ScriptHookDotNet is a .NET program. Proton ships Wine Mono, which crashes it
immediately (see *Why not...* below), so you need real Microsoft .NET 4.0. In
Desktop Mode, with the game **closed**:

1. Remove Wine Mono (Protontricks > Grand Theft Auto IV > default prefix >
   Run uninstaller > "Wine Mono Windows Support" > Uninstall), or from a terminal:

        protontricks 12210 -c 'wine uninstaller --list'
        protontricks 12210 -c 'wine uninstaller --remove "{GUID of Wine Mono}"'

2. **Delete the stand-in .NET 4 registry key.** A fresh Proton prefix contains a
   fake `NDP\v4` entry saying ".NET 4 is already installed". Microsoft's
   installer sees it, prints nothing and exits without installing anything. This
   is why `dotnet40` can look like it succeeded and still leave no .NET behind.

        protontricks 12210 -c 'wine reg delete "HKLM\Software\Microsoft\NET Framework Setup\NDP\v4" /f /reg:64'
        protontricks 12210 -c 'wine reg delete "HKLM\Software\Microsoft\NET Framework Setup\NDP\v4" /f /reg:32'

   (The second may say "unable to find the key" after the first; that's fine.)

3. Install .NET 4.0 and the runtimes:

        protontricks 12210 -q dotnet40 vcrun2005 vcrun2008 vcrun2010

   It prints warnings that dotnet40 "may not fully work on a 64-bit
   installation" and that it "does not yet fully work or install on wine". It did
   work here. A good sign is a populated
   `drive_c/windows/Microsoft.NET/Framework/v4.0.30319/` (hundreds of files, a real
   `clr.dll` of about 6.7 MB).

4. Prefer the native .NET loader:

        protontricks 12210 -c 'wine reg add "HKCU\Software\Wine\DllOverrides" /v mscoree /t REG_SZ /d native,builtin /f'

   (This is the same as adding `mscoree` as *Native, then Builtin* in winecfg.)

With Flatpak Protontricks, prefix the commands with
`flatpak run com.github.Matoking.protontricks` instead of `protontricks`.

### 6. Launch options

GTA IV > Properties > Launch Options:

    DXVK_HUD=0 WINEDLLOVERRIDES="dinput8=n,b" %command%

- `WINEDLLOVERRIDES="dinput8=n,b"` makes Wine use FusionFix's `dinput8.dll`
  (the ASI loader). Without it no mod loads.
- `DXVK_HUD=0` hides the DXVK overlay.
- Add `PROTON_LOG=1` while troubleshooting; the log lands at `~/steam-12210.log`.
  ScriptHookDotNet writes `ScriptHookDotNet.log` in the game folder, listing every
  script it found and any error.

### 7. Patch the FusionFix shader popup

On my setup a message box appeared at startup that the controller could not
dismiss. Run the script on your FusionFix plugin with the game closed. It refuses to
touch anything that isn't exactly what it expects, keeps `<file>.original`, and says
"already patched" if you run it twice:

    python3 scripts/patch_fusionfix_shader.py "<game folder>/plugins/GTAIV.EFLC.FusionFix.asi"

Then launch the game. If you never see the popup, you don't need the patch.

## Why the patch is needed

### `GTAIV.EFLC.FusionFix.asi`: shader warning popup that blocks the game

    ...\GTAIV\resource(77,12): warning X3571: pow(f, e) will not work for
    negative f, use abs(f) or conditionally handle negative values if you expect them

It comes from FusionFix's own embedded shader (line 77, column 12 is
`return pow(fFarDivNear, logDepth) * fNearPlane;`). On Windows the warning is
silent; under Wine it becomes a dialog. `fFarDivNear` is a far/near ratio and is
always positive, so wrapping it in `abs()` changes nothing at runtime.
`patch_fusionfix_shader.py` rewrites that line in place at the same length.
(If you can't press OK: touchscreen tap, or Steam+X for the keyboard and Enter.)
Consider also telling the FusionFix author.

## Script mod compatibility

- Real .NET **4.0** is what this setup has, not 4.5 or 4.8. A script mod compiled
  against newer .NET APIs (see the table below) can fail at start with a `MissingMethodException`
  in `ScriptHookDotNet.log`. I hit this once, with a call that exists only from
  .NET 4.5.1. I fixed that one by hand-editing the mod's DLL. That edit was specific
  to that mod and is not included here. The better fix is to ask the mod's author
  for a .NET 4.0 build.
- Some script mods want a specific ScriptHookDotNet build (for example 1.7.1.9) and
  a recent `aCompleteEditionHook`. Read each mod's requirements.
- Several mods running at once raise CPU load. The Deck ran hot (about 85 °C) and
  slow (about 25 fps) with a large mod pack, so add mods a few at a time.

## Mod compatibility with .NET 4.0

"Scanned" means the mod's files were read against the real .NET 4.0 libraries with
`scripts/check_net40.py` (nothing run). "In game" means it loaded on the Deck (checked in the
logs; "Loads, no errors" is not a full test of every feature). A scan pass is a good sign, not a guarantee. Results are for the versions listed,
checked December 2026. Mod pages that ask for .NET 4.7 or 4.8 failed the scan every time.

| Mod (Nexus) | Version | Kind | .NET 4.0 result | In game |
|---|---|---|---|---|
| [FusionFix](https://www.nexusmods.com/gta4/mods/716) | 5.1.2 | native | Works (needs the shader patch above) | Yes |
| ScriptHook + `aCompleteEditionHook` | 0.5.1 | native | Works | Yes |
| ScriptHookDotNet 1.7.1.8 | 1.7.1.8 | mixed-mode .NET | Works | Yes |
| [ScriptHookDotNet 1.7.2.0 fork](https://www.nexusmods.com/gta4/mods/1217) | 1.7.2.0 | mixed-mode .NET | Scan OK | Not tested |
| [Brucie's Autos](https://www.nexusmods.com/gta4/mods/1973) | 1.1 | compiled script | Scan OK | Loads, no errors in logs |
| [Map Reveal](https://www.nexusmods.com/gta4/mods/1854) | 1.6 | source script | No C# 6+ syntax found | Loads, no errors in logs |
| [GTA4Collectibles](https://www.nexusmods.com/gta4/mods/1998) | 1.1 | native plugin | No .NET needed | Loads, no errors in logs |
| [Liberty's Legacy Trainer](https://www.nexusmods.com/gta4/mods/100) | 2.4.1 | native plugin | No .NET needed | Loads, no errors in logs |
| [Survival (hunger and fuel)](https://www.nexusmods.com/gta4/mods/1532) | 1.4.0 | compiled script | **Fails**: uses `Environment.CurrentManagedThreadId` (.NET 4.5) | No |
| [ActivitiesPlus](https://www.nexusmods.com/gta4/mods/1571) | 1.4.2.1 | 10 compiled scripts | **Fails**: all ten use `Array.Empty` (.NET 4.6); Ambushes and CustomEvents also use `System.ValueTuple` (.NET 4.7) | Confirmed: scripts load, then throw every frame |
| [Pay 'n' Spray Overhaul](https://www.nexusmods.com/gta4/mods/1885) | 1.3 | compiled script | Scan OK | Loads, no errors in logs |
| [Enhanced Fighting and Euphoria](https://www.nexusmods.com/gta4/mods/1479) | v3 | source scripts + data | No C# 6+ syntax found | Loads, no errors in logs |
| [DayL's Natural Timecycle](https://www.nexusmods.com/gta4/mods/396) | 1.2.0 | data only (timecycle) | No .NET needed (needs FusionFix 5.0+) | Not tested |
| [GTA IV Overhaul](https://www.nexusmods.com/gta4/mods/1541) | 2.1 | compiled script (source included) | **Fails**: `Array.Empty`, `Environment.CurrentManagedThreadId`. Its page asks for .NET 4.7.2+ | No |
| [Crime and Consequence](https://www.nexusmods.com/gta4/mods/1708) | 0.83.0 | compiled script | **Fails**: `Array.Empty`. Its page asks for .NET 4.8 | No |
| [IV Vault Menu](https://www.nexusmods.com/gta4/mods/1806) | 0.5.0 | compiled script | **Fails**: `Array.Empty`, `CurrentManagedThreadId`, `ValueTuple`, `IReadOnlyList` and more. Asks for .NET 4.8 | No |
| [Liberty Taxi Service](https://www.nexusmods.com/gta4/mods/1492) | 1.2 | 2 compiled scripts | Scan OK | Not tested |
| [Street Dealer IV](https://www.nexusmods.com/gta4/mods/1908) | 4.1 | source script | **Fails**: uses C# 6/7 syntax (`$"..."` string interpolation, inline `out` declarations) that the game's C# 4 compiler can't build | No |

Textures and data-only mods (for example the Higher Resolution packs) don't use .NET
and are not affected. Trying one that fails usually shows up as `MissingMethodException`
or `TypeLoadException` in `ScriptHookDotNet.log` or the mod's own log. Mods that fail
can often be fixed by their author targeting .NET 4.0, or by rewriting the DLL.

Check a mod yourself before installing it:

    pip install dnfile
    # copy mscorlib, System, System.Core, System.Drawing and System.Windows.Forms .dll from
    # <prefix>/drive_c/windows/Microsoft.NET/Framework/v4.0.30319/ into a folder, e.g. net40/
    python3 scripts/check_net40.py --fx net40 path/to/unpacked/mod

## Why not Wine Mono, `dotnet48`, `dotnet452`?

- **Wine Mono** (Proton's default): ScriptHookDotNet starts, then a
  `NullReferenceException` is thrown in its script domain and the game exits with
  a black screen. This happened on Proton 11.0, Proton Experimental and GE-Proton.
- **`dotnet48`** in the 64-bit game prefix: the installer failed (status 67) for
  me on several Proton builds, before I found the stand-in registry key above.
  I did not retest it after finding that key.
- **`dotnet452`**: installed on top of `dotnet40` it never finished. Its repair
  step (`NETFXRepair.exe`) spun the CPU at about 250 % and the Deck shut itself
  down twice (about 20 minutes in, around 76 °C). Don't run it unattended; I
  recommend not trying it at all.
- **A 32-bit prefix + transplant**: I also got a working .NET 4.0 by building a
  throwaway 32-bit Wine prefix and copying `Microsoft.NET` and the native DLLs
  across. It got further than Mono but still crashed inside ScriptHookDotNet's
  startup; the recipe above (fresh prefix, delete the key, `dotnet40`) was what
  finally worked, so I'd skip this route.

## Troubleshooting

- **Black screen, game exits after ~20 s:** check `ScriptHookDotNet.log`. An exit
  with a managed exception around "SEARCHING FOR SCRIPTS" means .NET isn't really
  installed in the prefix (step 5).
- **Rockstar launcher stuck on "preparing to install":** step 3.
- **`dotnet40` ran but `Microsoft.NET/Framework/v4.0.30319` is empty or missing:**
  the stand-in registry key wasn't deleted (step 5.2). Check
  `drive_c/users/steamuser/AppData/Local/Temp/Microsoft .NET Framework 4 Setup*.html`
  for "already installed".
- **SSH works, then "connection refused":** after a restart sshd may not be
  running: `sudo systemctl enable --now sshd`.
- **Deck shuts down or gets very hot:** plug in the charger, cap the frame rate
  at 30, lower the TDP, and remove script mods until it settles.
- Back up the prefix (`cp -a .../compatdata/12210 ~/somewhere`) before changing it.

## Helper scripts: pull from Nexus Mods, push to the Deck

Copy `.env.example` to `.env` (it is gitignored) and fill it in. Never commit `.env`.

| Variable | Meaning |
|---|---|
| `NEXUS_API_KEY` | Your personal key from <https://www.nexusmods.com/settings/api-keys> |
| `DECK_HOST` / `DECK_USER` | Deck hostname (default `steamdeck.local`) and user (`deck`) |
| `DECK_INBOX` | Folder on the Deck where archives land (default `~/mods_inbox`) |

1. **Enable SSH on the Deck** (once, in Desktop Mode, after setting a password with `passwd`):
   `bash scripts/deck_enable_ssh.sh`
2. **Install your key** so later steps don't ask for a password:
   `bash scripts/deck_ssh_key.sh`
3. **Check the API key:** `python3 scripts/nexus.py check`
4. **Find and download a mod:** `python3 scripts/nexus.py files <mod_id>`, then
   `python3 scripts/nexus.py get <mod_id>` (latest MAIN file, saved in `downloads/`).
   **Free accounts:** Nexus only issues download links through the website. Click
   *Slow download*, copy the `nxm://...` link it produces and run
   `python3 scripts/nexus.py get <mod_id> --nxm 'nxm://...'`. Premium accounts can
   use `get` directly.
5. **Send to the Deck:** `bash scripts/push_to_deck.sh downloads/<mod_id>/*.zip`.
   This copies the archive to the inbox and unpacks it into `staging/`. It does not
   install anything: read the mod's page and copy the files it names into the game
   folder yourself.

Respect each mod's licence; archives are gitignored so they never enter this repo.

## Credits and legal

GTA IV is Rockstar's. FusionFix, ScriptHook, ScriptHookDotNet and the community
guide linked above belong to their authors. This repo contains only documentation
and one small script that modifies a file you already own. It does not contain, and
you should not redistribute, any patched binaries. The patch is unofficial and
unsupported. Use at your own risk.
