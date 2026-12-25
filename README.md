# Weird Cursor

A pixel Weird Cat that lives on your mouse pointer, all over your computer. Free, for Windows and Mac.

Your normal pointer stays as it is; the cat follows it around and stops right beside it. It walks, runs, sits, falls asleep when you stop, slaps when you click, rolls when you scroll and gets dizzy when you shake the mouse. Leave it alone for a bit and each cat does its own trick.

**Download:** [latest release](https://github.com/nett0eth/weird-cursor/releases/latest) · made by [Weird Cats](https://weirdcats.xyz)

## Install

**Windows:** download `Weird-Cursor-Setup-…-x64.exe` (it also runs on ARM laptops) and open it. Windows may say *"Windows protected your PC"* because the app is new and not signed: click **More info → Run anyway**. The cat appears right away and an icon shows up next to the clock.

**Mac:** download `Weird-Cursor-…-mac.dmg`, open it and drag Weird Cursor to Applications. The first time, macOS blocks apps that are not from the App Store or a paid Apple developer: open the app once, then go to **System Settings → Privacy & Security** and click **Open Anyway**. To let the cat react to clicks and scrolling, allow Weird Cursor in **Privacy & Security → Accessibility** and turn on *React to clicks and scroll* in its menu.

## Use

Click the cat icon next to the clock (Windows) or in the menu bar (Mac):

- **Cat:** Beanie, Rusty or Glitch
- **Size:** Small, Medium, Large, Huge
- **React to clicks and scroll**
- **Hide the cat**
- **Start with my computer** (off by default: the app only starts with your computer if you turn this on)
- **Check for updates**, **Quit**

## Is it safe?

The whole app is in this repository: about 330 lines of code in `src/`. It reads the pointer position and, if you turn it on, mouse clicks and scrolling, only to animate the cat. It does not read the keyboard, does not send anything over the internet, and needs no wallet. The only network call is the update check against this repository's releases (Windows).

The cat is drawn in a tiny transparent window that ignores the mouse, so it never gets in the way of your clicks.

## Build it yourself

```
npm install
npm start          # run it
npm run dist       # make an installer for this computer
```

Installers for both systems are built by GitHub Actions when a `v*` tag is pushed (`.github/workflows/build.yml`).

### New art

The cat's brain (`src/cat.js`) talks to the art through `src/art.js`, so the art can change without touching the app:

- `src/art/pack.json` lists the cats and their clips; `src/art/*.png` are the sprite sheets (one per cat). Format in [SHEETS.md](SHEETS.md).
- `npm run icons` remakes the app and tray icons from the first cat.
- `art.js` also has a `rig` engine that draws a cat from a skeleton script instead of sheets.

Then bump the version in `package.json`, push a tag, and the new installers come out on their own.

## License

Code: MIT (`LICENSE`). Weird Cats characters and art: all rights reserved (`ART-LICENSE.md`).
