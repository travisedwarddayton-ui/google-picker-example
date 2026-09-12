# Google Picker Example

A single static page that signs the user in with Google Identity Services, opens the
Google Picker over their Drive, and shows what the Picker returns. Grounded in Google's
quickstart (developers.google.com/workspace/drive/picker/guides/sample) and the web
integration guide (developers.google.com/workspace/drive/picker/guides/web-picker).

## Google Cloud project

| Item | Value |
|---|---|
| Project ID | `rtd-picker-example` |
| Project number (Picker App ID) | `1093745730203` |
| APIs enabled | Google Picker API, Google Drive API, API Keys API |
| Browser API key | created with gcloud; restricted to Picker + Drive and to the referrers `http://localhost:8460/*`, `http://127.0.0.1:8460/*`, `https://deathstar.tail944d3b.ts.net:8450/*`, `https://docs.google.com/*` (the docs.google.com referrer is required by the Picker) |
| Owner | travisedwarddayton@gmail.com (no organisation, no billing needed for these APIs) |

Credentials live in Proton Pass (vault of record) and in the local `pass` store under
`google/rtd-picker-example/` (automation cache read by `ops/write_config.sh`). Nothing
secret is committed; `web/config.js` is generated and git-ignored.

## One manual step: the OAuth web client

Google does not let a personal (no-organisation) project create the OAuth consent screen
or an OAuth client from the CLI, so this is done once in the console:

1. Open https://console.cloud.google.com/auth/overview?project=rtd-picker-example and
   complete **Get started**: app name `Google Picker Example`, support email your Gmail,
   audience **External**, contact email your Gmail. Leave it in **Testing**; add your
   Gmail under **Audience > Test users**.
2. Open https://console.cloud.google.com/auth/clients?project=rtd-picker-example and
   **Create client**: application type **Web application**, name `picker-example-localhost`,
   **Authorized JavaScript origins** `http://localhost:8460` and `http://127.0.0.1:8460`.
   No redirect URI is needed for a browser token client.
3. Copy the client ID (ends in `.apps.googleusercontent.com`) and store it:

       pass insert -m google/rtd-picker-example/oauth-web-client-id   # paste, Ctrl-D
       ops/write_config.sh

The page picks the new `config.js` up on reload.

## Run

    systemctl --user enable --now google-picker-example.service   # unit file in ops/
    xdg-open http://localhost:8460

From any device on the tailnet: https://deathstar.tail944d3b.ts.net:8450 (Tailscale
serve, HTTPS 8450 to 127.0.0.1:8460).

Public hostname: `ops/add_subdomain.py` publishes https://picker.realtimedata.ai through the
shared `apostles` Cloudflare tunnel (tunnel ingress + proxied CNAME, both on Cloudflare's
side, idempotent); `ops/remove_subdomain.py` is the exact inverse. It was published for a
test on 2026-09-12 and removed the same day; the hostname is currently OFF.

Sign-in from a URL works only if its origin is listed under Authorized JavaScript origins
on the OAuth client (console, Google Auth Platform > Clients). Registered so far:
`http://localhost:8460`, `http://127.0.0.1:8460`, `https://picker.realtimedata.ai`. Add
`https://deathstar.tail944d3b.ts.net:8450` there to sign in from the tailnet URL.

Click **Sign in and open the Picker**, choose files, and the page lists them and shows the
raw Picker response plus a Drive `files.get` for the first one.

## Scope

`https://www.googleapis.com/auth/drive.file`: the app only gets access to the files the
user picks or creates through it. It is a non-sensitive scope, so no Google verification
is needed for a Testing-mode app.
