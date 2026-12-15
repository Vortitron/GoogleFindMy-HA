# Google Find My Device login (add-on)

This add-on runs the one-time Google sign-in of the
[Google Find My Device integration](https://github.com/BSkando/GoogleFindMy-HA)
on your Home Assistant host. It is meant for Home Assistant OS and Supervised
installations, where you cannot start the integration's Docker login helper
(`custom_components/googlefindmy/docker-login/`) yourself.

The add-on is a thin wrapper around that helper. At every start it copies the
**installed** integration and runs its own login scripts, so the produced
`secrets.json` always matches the integration version you have installed. Chrome
runs inside the add-on; you drive it from your browser through a noVNC viewer,
which opens inside Home Assistant with **OPEN WEB UI** (ingress). That works on
every way you reach Home Assistant, also remotely, and needs no port and no
password. The viewer is also published on port 7900 for direct LAN access.

> [!NOTE]
> The add-on is experimental. It has not been tested on Home Assistant OS or
> Supervised yet: it was tested only as a plain Docker container on one amd64
> host, and its image build is checked for amd64 and aarch64 in CI. Please report
> problems and successes in the
> [issue tracker](https://github.com/BSkando/GoogleFindMy-HA/issues).

## Before you install

- Install the Google Find My Device integration first (for example through HACS).
  The add-on refuses to start without it.
- The add-on is **built locally** on your host; no image is downloaded ready-made.
  The first installation downloads a Chrome base image and builds an image of
  about 2.5 GB (measured on amd64). On a Raspberry Pi with an SD card this takes a long time; an SSD
  helps.
- Supported architectures: `amd64` and `aarch64`.

- The sign-in runs a full Chrome. At the first sign-in page the whole app was
  measured at about 480 MB (amd64); the second sign-in was not measured. On a
  host that is short of memory, run the login on another computer instead.

## The short way: let the integration do it

With an integration version that offers it, you need none of the steps below:

1. **Settings → Devices & services → Add integration → Google Find My Device →
   Sign in with Google**.
2. The integration adds this repository if needed, installs the app and starts
   it. The first time this takes a while, because the app is built on your host.
3. Home Assistant opens the sign-in. Sign in to Google there; the key vault may
   ask you to sign in a second time. When the page says you are signed in, close
   it and go back to the setup.

The integration then imports the result and deletes the file. **Remove the app
afterwards** is ticked by default and uninstalls the app; untick it to keep the
app, for example for a second account. A kept app gets its own options back. The
setup warns you first when the host has less than 1 GB of memory free.

The rest of this page is for starting the app by hand.

## Installation

[![Open your Home Assistant instance and show the add app repository dialog with this repository URL pre-filled.](https://my.home-assistant.io/badges/supervisor_add_addon_repository.svg)](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https%3A%2F%2Fgithub.com%2FBSkando%2FGoogleFindMy-HA)

The button opens your Home Assistant with this repository pre-filled. Without it:

1. In Home Assistant, open **Settings → Apps → Install app** (add-ons are called
   apps in current versions; older versions show **Settings → Add-ons → Add-on
   store**).
2. Open the menu (three dots, top right) → **Repositories**.
3. Add this repository URL:
   `https://github.com/BSkando/GoogleFindMy-HA`
4. Find **Google Find My Device login** in the store and install it.

## Options

| Option | Required | Meaning |
| --- | --- | --- |
| `google_email` | no | The Google account that owns your trackers. Empty: the account you sign in with is used. Set: sign in with **exactly this account** in the viewer, or the login stops. |
| `reauth` | no | Force a fresh sign-in even if a usable `secrets.json` exists. Also the way to switch to another account (see below). |
| `debug` | no | Verbose logging of the login and key steps. |
| `novnc_host` | no | The LAN address of your Home Assistant host (for example `192.168.1.20`). When set, the viewer uses HTTPS with a self-signed certificate. A loopback address (`127.0.0.1`, `::1`, `localhost`) is rejected. |
| `keyboard_layout` | no | Keyboard layout for the viewer, for example `de`. Helps when characters such as `@` do not arrive. |
| `locale` | no | Language of the Google sign-in pages, for example `de-DE`. |

## Usage

1. Optional: set `google_email` and save. Without it, the account you sign in
   with is used.
2. Start the add-on and click **OPEN WEB UI**. The viewer opens inside Home
   Assistant; until Chrome is up the page says it is waiting.
3. Instead of OPEN WEB UI you can use the direct viewer: the **Log** tab shows a
   line like `noVNC available at http://<address>:7900 (password: …)`.
   The password is new for every start. Open the address in your browser
   (replace `<home-assistant-host>` with your host's address if `novnc_host` is
   empty) and enter the password.
   With `novnc_host` set the address starts with `https://`; your browser warns
   about the self-signed certificate once, which is expected.
4. Wait until the Google sign-in page opens by itself in the viewer; on a slow
   machine this can take a few minutes. Sign in on that page and do not open
   another address, such as the Gmail website: the login waits for the result of
   the page it opened. The integration then reads the key vault, which may ask you
   to sign in a second time.
5. When the page says you are signed in, or the log shows `Goodbye!`, the sign-in
   is complete. The add-on then
   stops; stop it yourself if it keeps running.

The result is written to `/share/googlefindmy/secrets.json`.

### Import into the integration

The integration watches `/share/googlefindmy/secrets.json` by itself, so there
is nothing to copy:

- **First account:** add the integration (**Settings → Devices & services → Add
  integration → Google Find My Device**). The setup finds the file and offers to
  use it.
- **A further account** (for example a second household member): once the
  sign-in has finished, Home Assistant shows the account as a discovered
  integration; confirm it there.

After the import the integration deletes the imported copy from `/share`.

Integration versions from before this behaviour need the file's content pasted:
open `/share/googlefindmy/secrets.json` with the File editor add-on or through
the Samba share (`share/googlefindmy/secrets.json`), copy the whole content and
paste it into the field **Contents of secrets.json file** when you add the
integration. There, adding `/share/googlefindmy/secrets.json` to the option
**Additional secrets.json watch paths (one per line)** lets the integration pick
up a renewed file by itself.

### When the add-on stops with an error

- *Integration not found:* install the integration first, then start again.
- *`secrets.json` belongs to another Google account than the option
  `google_email`:* a file from another account is already in
  `/share/googlefindmy/`. Set `google_email` to the account you want, or delete
  the file to start over. The add-on never mixes two accounts in one file.
- *The Google account signed in to Chrome differs from `google_email`:* you
  signed in with another account than the option names. In sign-in 1 of 2
  nothing was saved; in sign-in 2 of 2 the key was not saved, and the result of
  sign-in 1 of 2 is kept.
  Check `google_email`, or enable `reauth` to switch to the signed-in account.
  After such a switch, set `google_email` to the new account before the next
  start.
- *The signed-in account could not be checked:* the Google page did not finish
  loading within two minutes. The result of sign-in 1 of 2 is kept; start the
  add-on again. If it happens every time, run the login on another computer, as
  described in the README of the integration.

The log never shows a value from `secrets.json`; account addresses appear
masked.

## After use

The add-on is only needed for the sign-in. Afterwards:

1. Stop the add-on if it is still running.
2. Check that `/share/googlefindmy/secrets.json` is gone once the integration
   has imported it (it deletes the imported copy itself); otherwise delete it.
   The file holds the credentials of your Google account.
3. Uninstall the add-on if you do not expect to sign in again soon; it frees
   about 2.5 GB. To sign in again later, install it again from the store.

### Updates

You do not need to update the add-on when you update the integration: it copies
the installed integration at every start. Home Assistant offers an add-on update
only when the add-on's own version changes, and automatic updates are off unless
you switch them on. An update rebuilds the image on your host, which takes as
long as the first installation.

## License and origin

GPL-3.0, like the integration. The container login design is adapted from
[sincze/GoogleFindMyTools @ `docker-novnc-auth`](https://github.com/sincze/GoogleFindMyTools/tree/docker-novnc-auth);
the integration is based on
[leonboe1/GoogleFindMyTools](https://github.com/leonboe1/GoogleFindMyTools).
