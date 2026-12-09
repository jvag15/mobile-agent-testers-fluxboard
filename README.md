# FluxBoard agent testers

Claude Code agents that test the [FluxBoard](https://github.com/uncoalesced/fluxboard) keyboard on
Android emulators, one phone per persona, in parallel on GitHub Actions. Each agent builds on the
same debug APK, uses FluxBoard as the phone's keyboard, types by tapping real keys, and writes a
bug report with screenshots.

Built on [mobile-agent-testers](https://github.com/pierridotite/mobile-agent-testers) by Pierre
Raffalli (MIT). See [NOTICE](NOTICE).

## What a run does

1. Builds `uncoalesced/fluxboard` (debug, `:app:assembleDebug`) on a GitHub runner.
2. For each persona in `personas.json`, boots an emulator with that persona's Android version,
   language, font size, theme, contrast and network, installs the APK, and makes FluxBoard the
   active keyboard (`ime enable` + `ime set`, read back and checked; the run stops if it did not take).
3. Opens a text field that cannot send anything and hands the phone to an agent following
   [AGENT_BRIEF.md](AGENT_BRIEF.md): typing, shift and caps, long-press alternates, space-bar
   scrub, autocorrect and suggestions, number and symbol pages, emoji, clipboard, password-field
   behaviour, layout against the system bars, landscape and accessibility.
4. Encrypts everything with `results_public.pem` before upload, because the logs of a public repo
   are public. Only the holder of the private key can read the reports.

Why the agents can't use `adb shell input text` here: it writes straight into the field and never
reaches the keyboard. It is blocked, along with `force-stop`, `pm clear` and `ime`, which would
unbind FluxBoard and leave the agent testing a different keyboard.

## One-time setup

The key pair and the passphrase secret are already handled when this repo is set up. You add the model
credential yourself:

```bash
claude setup-token                                   # prints a token for a Claude subscription
gh secret set CLAUDE_CODE_OAUTH_TOKEN                # paste it
# or an Anthropic API key:  gh secret set ANTHROPIC_API_KEY
```

### NVIDIA NIM

Claude Code speaks Anthropic's format and NIM speaks OpenAI's, so the workflow starts a small local
[LiteLLM](https://github.com/BerriAI/litellm) proxy ([scripts/nim_proxy.sh](scripts/nim_proxy.sh)) between them.
You only name the model and store the key:

```bash
gh secret set NVIDIA_NIM_API_KEY      # from build.nvidia.com
gh workflow run agent-testers.yml -f llm_base_url=nim -f model=<org/model-name> -f android_personas=zoe
```

Pick a NIM model that takes image input and supports tool calls: the agents steer from screenshots. Which
models do is on build.nvidia.com and changes, so check it, then read the first run's screenshots and report
before trusting the model with the other personas. The key is only given to the proxy step, not to the agent.

### Other providers

Any API that speaks Anthropic's Messages format works through `llm_base_url` and the `LLM_API_KEY`
secret ([docs/cheaper-models.md](docs/cheaper-models.md) lists endpoints). OpenAI models are reachable
through OpenRouter's Anthropic-compatible endpoint:

```bash
gh secret set LLM_API_KEY
gh workflow run agent-testers.yml -f llm_base_url=https://openrouter.ai/api -f model=<model that reads images> -f android_personas=zoe
```

## Run it

```bash
gh workflow run agent-testers.yml                          # zoe + anna on FluxBoard main
gh workflow run agent-testers.yml -f android_personas=all  # every Android persona
gh workflow run agent-testers.yml -f ref=<branch-or-sha> -f android_personas=zoe,ben
gh workflow run agent-testers.yml -f brief=briefs/settings.md -f android_personas=grace   # the app's own screens
gh workflow run agent-testers.yml -f bug_report="owner/repo#123"                          # reproduce one reported bug
gh workflow run agent-testers.yml -f map=robot -f android_personas=zoe                    # no model, no credit
gh run watch
bash scripts/collect.sh <run id>      # decrypts into runs/<id>/, writes SUMMARY.md
```

Inputs are listed in [docs/configuration.md](docs/configuration.md).

## Personas

[personas.json](personas.json) has Android personas for a keyboard: a glide-typing developer (`zoe`),
an Android 8 phone for the minSdk floor (`ben`), the newest Android with gesture navigation (`tariq`),
text sizes from 115% to 200%, a tablet, right-to-left, Turkish and emoji input, a colour-blind rider and
a flaky network. The iOS and web personas from the upstream project are still there but unused:
FluxBoard is Android-only.

## Limits

- Debug build, not the signed release: no R8, so it can be slower, and bugs that only exist after
  minification will not show. Release-only problems still need a device pass.
- `adb` cannot draw a glide with a corner, hold-then-drag on backspace, or multi-touch. The brief tells
  agents to say so rather than report them.
- An agent types a few words per screenshot, so a run costs more than upstream's $0.15 to $0.55 per
  phone figure. Start with one or two personas and read their screenshots before filing anything.
- A model's report is a lead, not a verdict. Open the screenshots.

## Privacy

No server, no analytics. Builds and agents run on your GitHub runners with your credentials, the
tested app's analytics hosts are blocked, and results are encrypted. See [PRIVACY.md](PRIVACY.md).

## Tests

```bash
python3 -m unittest discover -s tests
```

[MIT license](LICENSE).
