# linkedin-cli 🔗

**LinkedIn from your terminal.** Post, comment, connect, search, and analyze — all without leaving the CLI.

Free, open source alternative to PhantomBuster ($81/mo), Waalaxy ($39/mo), and other overpriced SaaS tools.

---

## Why This Exists

Every developer and growth hacker interacts with LinkedIn. But the options are:

| Tool | Price | Open Source? |
|------|-------|-------------|
| PhantomBuster | $81/mo | ❌ |
| Waalaxy | $39/mo | ❌ |
| Dripify | $59/mo | ❌ |
| Browser extensions | Free-ish | ❌ Sketchy |
| **linkedin-cli** | **Free** | **✅** |

There's `bird` for Twitter. There's `gh` for GitHub. There was nothing for LinkedIn. Until now.

## Features

| Feature | Command | Status |
|---------|---------|--------|
| 🔐 Login | `linkedin auth login` | ✅ |
| 📝 Post | `linkedin post "text"` | ✅ |
| 🖼️ Post with image | `linkedin post "text" --image photo.jpg` | ✅ |
| 💬 Comment | `linkedin comment <url> "text"` | ✅ |
| 👍 Like | `linkedin like <url>` | ✅ |
| 📰 Feed | `linkedin feed` | ✅ |
| 👤 Profile | `linkedin profile <username>` | ✅ |
| 🔍 Search | `linkedin search "query"` | ✅ |
| 🤝 Connect | `linkedin connect <url> --note "Hi!"` | ✅ |
| ⏰ Schedule | `linkedin schedule add "text" --at "2026-02-17 09:00"` | ✅ |
| 📊 Analytics | `linkedin analytics` | ✅ |
| 📋 Export | `linkedin connections export` | ✅ |

## Installation

```bash
# Install from source
git clone https://github.com/anderturing-debug/linkedin-cli.git
cd linkedin-cli
pip install -e .

# Install Playwright browsers (one-time)
playwright install chromium
```

### Requirements

- Python 3.10+
- Chromium (installed automatically by Playwright)

## Quick Start

```bash
# 1. Log in (opens a browser window)
linkedin auth login

# 2. Create a post
linkedin post "Excited to share my new open source project! 🚀"

# 3. Post with an image
linkedin post "Check this out" --image screenshot.png

# 4. View your feed
linkedin feed

# 5. Like a post
linkedin like "https://www.linkedin.com/feed/update/urn:li:activity:123456"

# 6. Comment on a post
linkedin comment "https://linkedin.com/feed/update/..." "Love this insight!"

# 7. View someone's profile
linkedin profile satyanadella

# 8. Search for people
linkedin search "machine learning engineer" --type people

# 9. Send a connection request
linkedin connect johndoe --note "Hey! Loved your talk at PyCon."

# 10. Schedule a post
linkedin schedule add "Monday motivation 🚀" --at "2026-02-17 09:00"

# 11. View scheduled posts
linkedin schedule list

# 12. Start the scheduler daemon
linkedin schedule run

# 13. Check your post analytics
linkedin analytics

# 14. Export connections to CSV
linkedin connections export -o network.csv
```

## Architecture

```
linkedin-cli/
├── linkedin_cli/
│   ├── cli.py            ← Click CLI groups & commands
│   ├── auth.py           ← Login flow, cookie management
│   ├── browser.py        ← Playwright context + stealth
│   ├── storage.py        ← SQLite (schedule, analytics, rate limits)
│   ├── selectors.py      ← All CSS/ARIA selectors (one place)
│   ├── utils.py          ← Delays, output helpers, config
│   └── commands/
│       ├── post.py       ← Create posts
│       ├── feed.py       ← View feed
│       ├── comment.py    ← Comment on posts
│       ├── like.py       ← Like posts
│       ├── profile.py    ← View profiles
│       ├── search.py     ← Search people/posts
│       ├── connect.py    ← Send connection requests
│       ├── schedule.py   ← Scheduled posting
│       ├── analytics.py  ← Post performance
│       └── connections.py← Export connections
├── tests/
├── pyproject.toml
└── .github/workflows/ci.yml
```

## Anti-Detection

LinkedIn is aggressive about detecting automation. This tool is built with stealth in mind:

- **Persistent browser profile** — reuses the same Chrome profile across sessions (not a fresh fingerprint each time)
- **Human-like delays** — random 1.5–4s pauses between actions
- **Random typing speed** — characters typed with 30–120ms inter-key delay
- **Randomized viewports** — picks from common desktop resolutions
- **User-agent rotation** — rotates through realistic Chrome UA strings
- **Stealth patches** — removes `navigator.webdriver` flag, fakes plugins/languages
- **Rate limiting** — hard cap of 100 actions/day with local tracking
- **Encrypted cookies** — session stored securely in `~/.linkedin-cli/`

## How It Works

1. **Login** opens a real Chromium browser. You type your credentials + handle 2FA yourself. No passwords are stored.
2. **Session cookies** are saved to a persistent browser profile in `~/.linkedin-cli/browser/`.
3. **Commands** launch a headless browser, load the session, perform the action, and exit.
4. **All actions** are logged to a local SQLite database for rate-limit enforcement.

## Configuration

Data is stored in `~/.linkedin-cli/`:

```
~/.linkedin-cli/
├── browser/        ← Chromium user data (cookies, cache)
├── cookies.json    ← Exported cookies (backup)
└── linkedin.db     ← SQLite (actions, scheduled posts, analytics)
```

## Development

```bash
# Clone and install in dev mode
git clone https://github.com/anderturing-debug/linkedin-cli.git
cd linkedin-cli
pip install -e ".[dev]"
playwright install chromium

# Run tests
pytest -v

# Lint
ruff check linkedin_cli/ tests/
```

## Contributing

Contributions welcome! Here's how:

1. Fork the repo
2. Create a feature branch (`git checkout -b feat/amazing-feature`)
3. Write tests for your changes
4. Ensure `pytest` and `ruff check` pass
5. Commit with [conventional commits](https://www.conventionalcommits.org/) (`feat:`, `fix:`, `docs:`)
6. Open a PR

### Ideas for contribution

- [ ] DM / messaging support
- [ ] Poll creation
- [ ] Article publishing
- [ ] Webhook notifications
- [ ] Docker container
- [ ] Config file support (YAML/TOML)

## ⚠️ Disclaimer

This tool automates a browser to interact with LinkedIn. Use responsibly:

- Respect LinkedIn's Terms of Service
- Don't spam people
- Keep automation volume reasonable
- Use at your own risk

This is a personal productivity tool, not a mass-automation platform.

## License

MIT © [Ander Turing](https://github.com/anderturing-debug)
