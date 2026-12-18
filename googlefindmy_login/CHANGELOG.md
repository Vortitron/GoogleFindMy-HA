# Changelog

## 0.4.7

- Optional, ticked on the sign-in page: fetch the owner-key versions of the
  account vault with one more sign-in on Google's Find Hub page, which can be
  skipped. 0.4.5 and 0.4.6 tried it without that sign-in; Find Hub refuses it.
- If Google asks for a second sign-in before the screen lock, it must be for
  the same account.

## 0.4.4

- Only the person who opened the sign-in can see and use it until it is over.
- The page warns when Home Assistant is open over `http://`.
- A sign-in tab that was closed and opened again goes on where it was, with the
  keyboard on phones as well.

## 0.4.0 to 0.4.3

- A new, small app: one Chromium without a desktop, shown on a page of its own.
  About 270 MB to download instead of a build of about 3 GB on your host, and no
  noVNC, port or password.
- Works on a phone, with the phone's own keyboard and for screen lock patterns.
- Usually one Google sign-in instead of two.
- Requests for a passkey or security key are declined, so that Google offers
  another way.
- The options of the old app are gone.

## 0.3.0

- The integration can run this app itself: **Add integration → Google Find My
  Device → Sign in with Google** installs and starts it, opens the sign-in and
  imports the result. Starting the app by hand works as before.
- The page says when the sign-in is over, so you know when to close the tab.
- The desktop is 1280x800 instead of 1920x1080, which is easier to read inside
  Home Assistant and needs less memory.

## 0.2.1

- The option `google_email` is optional. Left empty, the login uses the
  account you sign in with, so nothing needs to be typed in the add-on
  configuration. Before, saving the configuration with the field empty failed
  with "expected an email address". A value still pins the account as before.

## 0.2.0

- The viewer opens inside Home Assistant: start the add-on and click
  **OPEN WEB UI** (ingress). No port, address or password to copy, and it works
  however you reach Home Assistant, also remotely. An nginx front in the add-on
  admits only the Supervisor's ingress proxy and passes the per-run viewer
  password to noVNC itself. The direct viewer on port 7900 works as before.

## 0.1.3

- The add-on now checks for and copies the installed integration as root, so it
  also starts when `/homeassistant` is not readable for the login user
  (BSkando/GoogleFindMy-HA#260). The check for a symbolic link at
  `/share/googlefindmy` likewise runs as root. `/share` must still be
  accessible to the login user, because the sign-in writes there.

## 0.1.2

- The image no longer installs `beautifulsoup4`. Neither the add-on nor the
  integration uses it. No functional change.

## 0.1.1

- The project link of the add-on points to the upstream repository
  `BSkando/GoogleFindMy-HA`, where the add-on is installed from. No functional
  change.

## 0.1.0

- First version: runs the docker-login helper of the installed Google Find My
  Device integration and writes `secrets.json` to `/share/googlefindmy/`.
  Experimental, not tested on Home Assistant OS.
