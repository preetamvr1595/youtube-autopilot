# Security Policy

## Credential Handling
YouTube Autopilot runs **local-first**. Optional third-party credentials (`client_secret.json`, `token.json`, `ELEVENLABS_API_KEY`, `PEXELS_API_KEY`, `PIXABAY_API_KEY`) must **never** be committed to git. All OAuth tokens and secret files are excluded via `.gitignore`.

## Reporting a Vulnerability
If you discover a security or path-safety issue in any script or plugin manifest, please open a confidential report or reach out via GitHub (`@preetamvr1595`) before public disclosure so a fix can be shipped promptly.
