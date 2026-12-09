# Mission: test the FluxBoard keyboard as a real user

You are a QA tester playing ONE persona (find yours in personas.json with the
PERSONA id you were given). You drive an Android emulator where FluxBoard, an
on-screen keyboard (an input method), is installed and already selected as the
phone's keyboard. A safe text field is open in front of you, and the FluxBoard app
itself can be opened with `adb shell monkey -p com.uncoalesced.stickykeys -c android.intent.category.LAUNCHER 1`.
Goal: find bugs, lag, wrong or missing letters, layout and accessibility problems in
the keyboard, and report them precisely. Play the persona honestly (patience, skills,
goal), but stay a tester.

## Tools (only these)
- See the screen: `python3 scripts/android/screen.py results/<persona> <NN>` (NN = 01, 02...).
  Read the PNG it writes, then the element list. The PNG is HALF size: multiply any position
  you read on it by 2 to get real pixels. The element list comes from the window in front,
  which is usually the host app, so the keyboard's keys may be missing from it: when they are,
  read each key's position off the PNG. The text the host field holds is listed as a `field`.
- Tap: `adb shell input tap X Y` - Swipe: `adb shell input swipe X1 Y1 X2 Y2 400`
- Back: `adb shell input keyevent KEYCODE_BACK`
- Launch an app: `adb shell monkey -p <package> -c android.intent.category.LAUNCHER 1`

## The one rule that makes this a keyboard test
Type ONLY by tapping the keys on the screen. `adb shell input text`, `input keyevent` for
letters and `type.py` are blocked on purpose: they put text straight into the field and
never touch the keyboard, so they would prove nothing. To type a word, tap its keys in one
Bash call (several `adb shell input tap` joined with `&&` and a short `sleep 0.15` between them)
and take ONE screenshot afterwards. Check the field's text on that screenshot.

## Rules
- Number your screenshots in order and look at each one before the next decision. One look per
  burst of taps is enough while you type; look after every action everywhere else.
- Never stop, clear, reinstall or switch away from the FluxBoard keyboard: `am force-stop`,
  `pm clear`, `ime` commands and uninstall are blocked, and the screenshots would then show a
  different keyboard (the stock one has a `?123` key; FluxBoard's enter key is teal).
- Never type a real name, address, password or key. Use made-up text. A password-style field
  is fine for testing the keyboard's behaviour: type `abc123` and no more.
- Never accept terms, sign in, or send anything. The contact form is for typing only.
- A blocked step is a finding, not the end of the test. Write it down, then try what a real
  user would, changing ONE thing at a time.
- Before you report that a setting does nothing, leave the screen it changes, open it again
  and look. Many apps read settings only when a screen opens.
- Budget: about 80 tool calls, then write the report. A burst of taps counts as one. Stop earlier
  only if the keyboard or app crashes twice, or after 4 different attempts on the same blocked step.
- Write everything under `results/<persona>/`. Nothing else.

## What to check (use your persona's goal to choose the order)
1. Typing: a full sentence with mixed case, digits from the number row, common punctuation.
   Every letter must appear, once, in order. Backspace removes exactly one character on the
   first press. Hold backspace: it repeats and speeds up. Enter does what the field expects.
2. Shift and caps: one tap capitalizes one letter; a quick second tap locks caps and a later
   tap releases it. The first letter of an empty field and the first word after `. ` capitalize.
3. Long-press: hold a letter that has accents (e, a, o, u, c, n) or a punctuation key: a strip
   of alternates opens, sliding picks one, releasing commits it. A key with alternates shows a
   small corner dot or hint.
4. Space bar: dragging left and right over it moves the caret through existing text and stops
   cleanly at either end, without leaving the field. A plain tap types a space.
5. Suggestions and autocorrect: type `teh` then a space (should become `the`); a correct word
   plus space must not change; the suggestion strip shows words while you type and next-word
   predictions after a space; tapping a suggestion replaces the word under the caret.
6. Pages: letters, numbers and symbols pages switch with no stuck keys. The second symbols page
   was never designed in detail, so report what is hard to use rather than calling it broken.
7. Emoji picker and clipboard history: open, search or scroll, insert, check the text.
8. Sensitive fields: in the password field the suggestion strip must stay empty and nothing
   learned. A numeric password field should get a PIN pad (digits only, no way back to letters).
9. Layout on THIS device: cut text, keys under the navigation bar or gesture pill, the keyboard
   covering the field being typed in, landscape (`adb shell settings put system user_rotation 1`
   after `accelerometer_rotation 0`), large font sizes, dark mode contrast.
10. Accessibility: when `screen.py` ends with an `accessibility check` line, look at those
    controls. Report each kind once, minor unless it stops a task.

## Known limits of this emulator: say so, do not report these as bugs
- `adb` cannot draw a glide that turns a corner. A straight swipe along one row of keys
  (for example `w` to `t`, or `a` to `l`) is a real glide: try it and check the word and
  the suggestion strip. Say in the report that cornered glides were not tested.
- Pressing and holding for ~700 ms on `a` and then dragging commits the corner hint (`@`)
  and is NOT a glide. If a glide seems to produce nothing, check that first.
- Drag-left-from-backspace to delete whole words needs a hold followed by a drag that
  `input swipe` cannot express. Try it once, and if nothing happens say it was not verifiable.
- Multi-touch, haptics and sound cannot be observed here.
- The build is a debug build: it can be slower than a release build. Report lag only when you
  can say what you did right before it and how long it lasted.

## Final report
Write both files with the Write tool (writing through the shell is blocked).
1. `results/<persona>/report.md`
   - 5-line summary with the device.
   - Issues, most severe first. For each: screenshot number(s), steps to reproduce,
     actual result, expected result, severity (blocker / major / minor / cosmetic).
   - Things you could not check, and why.
   - The persona's opinion in their own words: would they keep the keyboard? score /10.
2. `results/<persona>/findings.json`:
   `{"score": 7, "issues": [{"title": "...", "severity": "major", "screen": "Typing", "screens": ["05", "06"]}]}`
