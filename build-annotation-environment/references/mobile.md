# Continue coding on your phone

Save a decision on your computer, open the same assignment on your phone, and resume at the next unfinished passage. Your computer holds the saved answers. Your phone needs a connection, and the computer has to stay awake, signed in and online.

This optional setup connects one reviewer’s devices through [Tailscale Serve](https://tailscale.com/docs/features/tailscale-serve). The normal desktop and team workflows still run offline. Try the fictional notices first. Use study materials only if your research agreement allows remote access from both devices.

**If you already have a [reader folder](reader.md)**, follow the device checks in step 1 below. In that folder, run `python3 run.py --open` instead of the practice app. In a second terminal in the same folder, run `python3 mobile.py --app-port PORT`, replacing PORT with the number printed by the reader. Follow steps 4 through 6 with the bridge’s address. Confirm the expected next decision without submitting test answers in a real study. Each coder connects to their own assignment on their own computer.

## Try four fictional notices

You need Python 3.9 or later on the computer. Run the commands below from the folder containing `SKILL.md`. Keep each command running in its own terminal while you work.

1. [Install Tailscale](https://tailscale.com/download) on both devices. Sign in with the same personal account. Connect the phone’s VPN. On the computer, check `tailscale status` and confirm the phone appears. Use a trusted, untagged computer with MagicDNS. Check `tailscale serve status` before proceeding. If the intended port is in use, leave that service alone.
2. Start the practice app on the computer.

   ```sh
   python3 examples/phone_demo.py
   ```

   Open [the desktop example](http://127.0.0.1:9173/dashboard). Answer the first notice and select **Save and continue**. Only the four fictional notices are available. The example records saved decisions and their revisions in `phone-demo.sqlite` in the working directory.

3. Start the bridge. It reads the local Tailscale account and computer name. It does not change network settings.

   ```sh
   python3 scripts/mobile.py --app-port 9173
   ```

4. Start private sharing in a third terminal. Use **Serve**. Keep **Funnel** off. Never point Serve directly at your coding app or a study folder.

   ```sh
   tailscale serve http://127.0.0.1:9174
   ```

   HTTPS may require approval by the network administrator. Check the [certificate privacy details](https://tailscale.com/docs/how-to/set-up-https-certificates) before approving. To use HTTP inside the encrypted Tailscale connection instead, restart the bridge with `--http` and use `tailscale serve --http=80 http://127.0.0.1:9174`. The browser will show HTTP. Use the matching scheme and exact full device name printed by the bridge.

5. Paste the phone URL ending in `/dashboard` into Safari or Chrome on the phone. The phone’s own localhost address will not reach the computer. Confirm that notice two appears. Save it, reload the desktop page and look for notice three. You can bookmark the phone URL or add it to the home screen.
6. Stop Serve with Ctrl+C first, then stop the bridge and practice app the same way. Check `tailscale serve status` before reusing either port. For another practice session, use the same working directory to resume saved work.

If the CLI uses a custom path or daemon socket, supply `--tailscale /path/to/tailscale` or `--socket /path/to/socket` to the bridge and use that same client and socket for Serve. Restart the bridge if the computer’s Tailscale account changes.

## Connect your own coding tool

Give your coding agent the following instruction.

> Keep the existing codebook, assignments, desktop saves and revision history. Read references/mobile.md and scripts/mobile.py. Check the app against the bridge contract. Give each reviewer access only to their own packet. Adapt the app to use the same revision-checked saves from the desktop and phone, with readable text, large controls, source context and a clear save confirmation. Test with a fictional packet before using real data. Leave sharing off until I enable it.

The example demonstrates the connection and one decision field. It does not import research packets or calculate agreement. For your own app, change `--app-port` to the port of its local server. A static HTML file or a browser-only save store needs a server adapter. Use the [team workflow](team.md) for independent assignments and final imports.

### Bridge contract

- Bind the app to `127.0.0.1`. Serve the bridge only through Tailscale Serve on the same trusted, single-user computer. The bridge trusts identity headers supplied by Serve. Other processes on the computer could supply those headers directly. Do not use this setup on a shared host or as a team access system.
- Serve a self-contained UTF-8 HTML page at `GET /dashboard`. Use relative requests. The bridge maps `/` to that page and accepts only JSON from the API. Keep the page free of external scripts and use text-safe rendering for source material.
- `GET /api/bootstrap` supplies one reviewer's neutral assignment, their own saved decisions, revisions and a session token. Optionally support `GET /api/source?id=ID` with a short alphanumeric, underscore or hyphen ID. Check source membership on the app server. Never include owner reports, other reviewers, sampling indicators, predictions or secrets. No arbitrary files, originals or export routes are forwarded.
- `POST /api/save` sends JSON up to 256 KiB with `X-Review-Token`. The bridge checks the exact remote host, login and browser origin before forwarding to the loopback origin. The app must validate the token and revision and save atomically. Return JSON with the saved revision or HTTP 409 on a stale edit. Reload before resolving a conflict. Keep the draft visible after a failed save.
- Use one device at a time. Reload when switching devices. Unsaved edits stay in the current tab. If the connection drops, verify the last save before trying again. Work offline on the computer if remote access is unavailable.
- Verify the bridge with `python3 examples/test_mobile.py`. Before real coding, test a denied account, narrow screen, interrupted session, conflicting saves, and the desktop export against your own app.

## Troubleshooting

If the page does not open, paste the full address into the phone’s browser, check both Tailscale connections and keep all three processes running. A 403 response usually means the account, URL or origin differs. For 502 or 503, check the desktop URL and app port. If a field is missing, review the app’s routes and codebook before recording a decision.
