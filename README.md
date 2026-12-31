# Overtime NHL 24: the original look

The familiar Overtime design, kept for players who prefer it. It stopped at v0.1.43 for UI and AI assistant changes; v0.1.44 adds fixes only. For the new look and new features, go to [Overtime-NHL24](https://github.com/tallcedar-iptv/Overtime-NHL24).

**[Download 0.1.44](https://github.com/tallcedar-iptv/Overtime-NHL24-OG-UI/releases/latest)** · [First-time setup](#first-time-setup) · [Guide](docs/GUIDE.md)

Current version: **0.1.44** · [What's new in 0.1.44](https://github.com/tallcedar-iptv/Overtime-NHL24-OG-UI/releases/tag/v0.1.44)

> **To keep this look, use 0.1.44.** Its update button only checks this page. The one in 0.1.43 offers the new look.

## Screenshots

Click a picture to see it full size.

| **Setup** | **Roster** | **Lines** |
|:---:|:---:|:---:|
| [![Setup](docs/screenshots/setup.png)](docs/screenshots/setup.png) | [![Roster](docs/screenshots/roster.png)](docs/screenshots/roster.png) | [![Lines](docs/screenshots/lines.png)](docs/screenshots/lines.png) |
| **Jerseys in 3D** | **Textures** | **Team pictures and colours** |
| [![Jerseys in 3D](docs/screenshots/suite-jerseys.png)](docs/screenshots/suite-jerseys.png) | [![Textures](docs/screenshots/suite-textures.png)](docs/screenshots/suite-textures.png) | [![Team pictures and colours](docs/screenshots/suite-teams.png)](docs/screenshots/suite-teams.png) |
| **Scorebug: Prime Video** | **Scorebug: ESPN+** | **Center Ice** |
| [![Scorebug: Prime Video](docs/screenshots/suite-scorebug.png)](docs/screenshots/suite-scorebug.png) | [![Scorebug: ESPN+](docs/screenshots/suite-scorebug-espn.png)](docs/screenshots/suite-scorebug-espn.png) | [![Center Ice](docs/screenshots/suite-centerice.png)](docs/screenshots/suite-centerice.png) |
| **Roster update** | **Strategy** | **Gameplay Tuner** |
| [![Roster update](docs/screenshots/patch.png)](docs/screenshots/patch.png) | [![Strategy](docs/screenshots/strategy.png)](docs/screenshots/strategy.png) | [![Gameplay Tuner](docs/screenshots/suite-tuner.png)](docs/screenshots/suite-tuner.png) |
| **Power play lines** | **All texture types** | **Mods** |
| [![Power play lines](docs/screenshots/lines-power-play.png)](docs/screenshots/lines-power-play.png) | [![All texture types](docs/screenshots/suite-textures-all.png)](docs/screenshots/suite-textures-all.png) | [![Mods](docs/screenshots/mods.png)](docs/screenshots/mods.png) |

## First-time setup

You need Windows 10 or 11 (64-bit) and your own NHL 24 files. **No game files are included.**

**1. Download.** Get `Overtime-NHL24-0.1.44.zip` from [Releases](https://github.com/tallcedar-iptv/Overtime-NHL24-OG-UI/releases) and extract it to a folder you can write to, such as `C:\Games\Overtime`.

**2. Add your files** next to `OvertimeNHL24.exe`:

| Add | What it is | Needed for |
|---|---|---|
| `game\` | Your NHL 24 US base game, version 01.00 (`CUSA37933`) | Playing |
| `game-UPDATE\` | Your US 1.60 update, extracted | Suite changes and mods |
| `oo2core_9_win64.dll` | The Oodle library | Viewing and changing textures |

<img width="640" alt="The Overtime folder with game, game-UPDATE and oo2core_9_win64.dll added" src="https://github.com/user-attachments/assets/7fd26efb-acd2-4d5f-baec-38778294c974" />

**3. Start `OvertimeNHL24.exe`.** If Windows warns about it, choose **More info**, then **Run anyway**.

**4. Choose your game.** On **Setup**, press **Find game...** and pick the `game` folder. Leave the build on **Tallcedar-native**.

**5. Make a roster.** Press **Play NHL 24**. In the game, open **Customize Rosters**, save a custom roster, and close the game.

**6. Update it to today's NHL.** In Overtime, select that roster on **Setup**. Open **Patch**, press **Check**, then **Apply**, then **Save**.

**7. Load it.** In the game: **Customize Rosters**, **Load Custom Roster**. Then start a new Franchise or Season.

## What you can do

- **Edit your roster:** players, trades, lines and strategies, with undo and backups.
- **Update to today's NHL:** **Roster update** for moves, numbers, lines and AHL clubs, or **Roster + ratings** to add the Ratings Model, which uses data from MoneyPuck.com, the NHL and the AHL.
- **Change the look in the Suite:** jerseys, textures, scorebug, center ice and team colours.
- **Tune the gameplay** and **install mod packages** you already have.

The [Guide](docs/GUIDE.md) explains every page and the known limits. Report problems on the [Issues page](https://github.com/tallcedar-iptv/Overtime-NHL24-OG-UI/issues).

## Credits

Built on Overtime by MatusRiedl and Iksperial, hilals' NHL 24 Roster Tool, the NHL 24 PC builds by hilals and HajDEO, and shadPS4. The Suite uses formats from Centre Ice Mods. The 3D jersey view and Tuner follow the work of Sonku and nkerling10 in [Hockey Modding Suite](https://github.com/sonkumodz/hockeymoddingsuite) and The Ice House's realism list. Emulator ideas and code also come from NHL24PC V3.2 by LEVASTAK. Full list: [NOTICE.md](NOTICE.md).

Licensed under [GPL-2.0-or-later](LICENSE).
