# Changelog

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
