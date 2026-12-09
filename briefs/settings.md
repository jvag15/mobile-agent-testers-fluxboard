# Brief: the FluxBoard app screens

Read AGENT_BRIEF.md first: its tools, rules and final report files all apply, and the
keyboard stays selected the whole time. Only the mission changes: you go through the
FluxBoard app itself (open it with `adb shell monkey -p com.uncoalesced.stickykeys -c android.intent.category.LAUNCHER 1`)
instead of typing into the contact form. Typing is still done only by tapping keys.

Go through, in the order your persona would:

1. First launch: what the app says about turning the keyboard on. The phone's keyboard is
   already enabled and selected, so check that the screens reflect that and do not ask for
   something already done.
2. Keyboard settings: every switch and slider (auto-capitalize, autocorrect, suggestions,
   haptics, key height, number row, space below keys). After each change, go back to the
   keyboard and check that it took effect, then change it back. A control that moves but does
   nothing is a finding, and so is one that looks frozen.
3. The "Your typing" card: type a few sentences in the contact form, come back, and check the
   numbers move. Reset must clear them.
4. Themes and layouts: switch a theme, open the theme editor, change one colour, check the
   keyboard follows. Open the layout editor. An unreadable combination (text the same colour as
   its key) is a finding.
5. Stickers, emoji and clipboard screens, as far as they open without an account or any network.
6. Every screen: cut or overlapping text, controls under the system bars, labels at your font
   size, and the accessibility check line from screen.py.

Anything that asks for a login, a payment or a real file is out of scope: write it down and move on.

The report and findings.json follow AGENT_BRIEF.md. Add a line `Screens visited:` to report.md
listing the screens you reached, so a later run can see what was left out.
