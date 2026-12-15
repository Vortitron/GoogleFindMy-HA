# tests/test_addon_login_ingress.py
"""The add-on shows the sign-in viewer inside Home Assistant (ingress).

* ``config.yaml`` turns ingress on at port 8099; the direct viewer port stays.
* The nginx template admits only the Supervisor's ingress proxy, proxies the
  viewer including its WebSocket, and serves the per-run password only from the
  file ``entrypoint.sh`` writes.
* The landing page builds every address from its own path (Home Assistant serves
  it under ``/api/hassio_ingress/<session>/``) and puts the password into the
  fragment, never into the query.
* ``run.sh``'s part (render the template, start nginx, hand over the password
  file and the flag) is tested in ``tests/test_addon_login_run_sh.py``.
* ``entrypoint.sh`` writes the minted password to ``GFMY_NOVNC_PASSWORD_FILE``
  with mode 0600, and only when that variable is set.
* The sign-in notice points to OPEN WEB UI only when the add-on set the flag.
"""

from __future__ import annotations

import os
import stat
import subprocess
from pathlib import Path
from typing import Any

import pytest
import yaml

from custom_components.googlefindmy.Auth import auth_flow
from tests.test_docker_login_hardening import _extract_shell_block

ROOT = Path(__file__).resolve().parents[1]
ADDON = ROOT / "googlefindmy_login"
INGRESS = ADDON / "ingress"
ENTRYPOINT = (
    ROOT / "custom_components" / "googlefindmy" / "docker-login" / "entrypoint.sh"
)
SUPERVISOR_INGRESS_IP = "172.30.32.2"


def _config() -> dict[str, Any]:
    data = yaml.safe_load((ADDON / "config.yaml").read_text(encoding="utf-8"))
    assert isinstance(data, dict)
    return data


def _template() -> str:
    return (INGRESS / "nginx.conf.template").read_text(encoding="utf-8")


def _code(text: str) -> list[str]:
    return [
        line.strip()
        for line in text.splitlines()
        if line.strip() and not line.strip().startswith("#")
    ]


# --- manifest and build -------------------------------------------------------


def test_ingress_is_on_at_the_template_port() -> None:
    config = _config()
    assert config["ingress"] is True
    assert config["ingress_port"] == 8099
    assert "listen 8099;" in _code(_template())


def test_dockerfile_installs_nginx_and_copies_the_ingress_files() -> None:
    lines = [
        line.strip()
        for line in (ADDON / "Dockerfile").read_text(encoding="utf-8").splitlines()
    ]
    assert "&& apt-get install -y --no-install-recommends nginx \\" in lines
    assert (
        "COPY ingress/index.html ingress/nginx.conf.template /opt/gfmy-ingress/"
        in lines
    )


# --- nginx template -----------------------------------------------------------


def test_template_admits_only_the_supervisor_ingress_proxy() -> None:
    code = _code(_template())
    allows = [line for line in code if line.startswith("allow ")]
    assert allows == [f"allow {SUPERVISOR_INGRESS_IP};"]
    assert "deny all;" in code
    # Server-level rules: no location may admit anyone else.
    assert code.index("deny all;") < code.index("location = / {")


def test_template_proxies_the_viewer_and_its_websocket() -> None:
    code = _code(_template())
    assert "proxy_pass @VIEWER_SCHEME@://127.0.0.1:7900;" in code
    assert "proxy_set_header Upgrade $http_upgrade;" in code
    assert "proxy_set_header Connection $connection_upgrade;" in code


def test_template_serves_the_password_only_from_the_entrypoint_file() -> None:
    text = _template()
    assert "alias /tmp/gfmy-ingress/viewer-password;" in _code(text)
    assert "alias /tmp/gfmy-ingress/result;" in _code(text)
    assert "access_log off;" in _code(text)
    assert "daemon off;" in _code(text)


# --- landing page ------------------------------------------------------------


def test_landing_page_keeps_the_password_out_of_the_query() -> None:
    page = (INGRESS / "index.html").read_text(encoding="utf-8")
    assert 'base + "gfmy-viewer-password"' in page
    assert 'base + "vnc.html#&"' in page
    assert "vnc.html?" not in page
    # The end of the sign-in is shown in this page, around the viewer.
    assert 'base + "gfmy-result"' in page
    # Every address is relative to the ingress path of the page itself.
    assert "window.location.pathname" in page
    assert '"websockify"' in page


# --- entrypoint.sh -----------------------------------------------------------


def _password_block() -> str:
    return _extract_shell_block(
        ENTRYPOINT.read_text(encoding="utf-8"),
        banner="# --- Per-run noVNC password",
        opener='if [ "${GFMY_NOVNC_HARDEN:-}" = "1" ]; then',
        must_contain=("export SE_VNC_PASSWORD=", "GFMY_NOVNC_PASSWORD_FILE"),
        max_lines=80,
        label="the per-run password block",
    )


def _run_password_block(env: dict[str, str]) -> str:
    script = _password_block() + '\nprintf "%s" "${SE_VNC_PASSWORD:-}"\n'
    return subprocess.run(
        ["bash", "-c", script],
        env={"PATH": os.environ.get("PATH", "/usr/bin:/bin"), **env},
        capture_output=True,
        text=True,
        timeout=30,
        check=True,
    ).stdout


def test_entrypoint_writes_the_minted_password_private(tmp_path: Path) -> None:
    target = tmp_path / "viewer-password"
    password = _run_password_block(
        {"GFMY_NOVNC_HARDEN": "1", "GFMY_NOVNC_PASSWORD_FILE": str(target)}
    )
    assert len(password) == 8
    assert target.read_text(encoding="utf-8") == password
    assert stat.S_IMODE(target.stat().st_mode) == 0o600


def test_entrypoint_writes_no_password_file_unless_asked(tmp_path: Path) -> None:
    password = _run_password_block({"GFMY_NOVNC_HARDEN": "1", "HOME": str(tmp_path)})
    assert len(password) == 8
    assert list(tmp_path.iterdir()) == []


# --- sign-in notice ------------------------------------------------------------


def test_notice_points_to_open_web_ui_in_the_add_on(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("GOOGLEFINDMY_NOVNC_URL", "http://192.0.2.10:7900")
    monkeypatch.setenv("GOOGLEFINDMY_NOVNC_PASSWORD", "s3cr3t-run")
    monkeypatch.setenv("GOOGLEFINDMY_NOVNC_INGRESS", "1")
    notice = auth_flow.container_sign_in_notice(heading="h", last_step="s")
    step = notice.splitlines()[2]
    assert step == (
        "[AuthFlow]   1. Click OPEN WEB UI on the add-on page (no password needed), "
        "or open http://192.0.2.10:7900 (password: s3cr3t-run)."
    )


def test_notice_is_unchanged_without_the_flag(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("GOOGLEFINDMY_NOVNC_INGRESS", raising=False)
    monkeypatch.setenv("GOOGLEFINDMY_NOVNC_URL", "http://192.0.2.10:7900")
    monkeypatch.setenv("GOOGLEFINDMY_NOVNC_PASSWORD", "s3cr3t-run")
    notice = auth_flow.container_sign_in_notice(heading="h", last_step="s")
    assert "OPEN WEB UI" not in notice


# --- unused programs of the base image ----------------------------------------------


def _run_unused_programs_block(conf_dir: Path, tmp_path: Path) -> str:
    """Run the block with ``sudo`` replaced and return its ``_grid_off``."""
    text = ENTRYPOINT.read_text(encoding="utf-8")
    start = text.index("# --- Unused programs off ---")
    end = text.index("# --- end Unused programs off ---")
    stub = tmp_path / "sudo"
    stub.write_text('#!/usr/bin/env bash\nexec "$@"\n', encoding="utf-8")
    stub.chmod(0o755)
    return subprocess.run(
        [
            "bash",
            "-euo",
            "pipefail",
            "-c",
            text[start:end] + 'printf "%s" "${_grid_off}"',
        ],
        env={
            "PATH": f"{tmp_path}:{os.environ.get('PATH', '/usr/bin:/bin')}",
            "GFMY_SUPERVISOR_CONF_DIR": str(conf_dir),
        },
        capture_output=True,
        text=True,
        timeout=30,
        check=True,
    ).stdout


def test_entrypoint_turns_off_only_the_unused_programs(tmp_path: Path) -> None:
    conf_dir = tmp_path / "conf.d"
    conf_dir.mkdir()
    (conf_dir / "selenium.conf").write_text(
        "[program:novnc]\nautostart=true\n\n"
        "[program:selenium-standalone]\nautostart=true\nautorestart=false\n",
        encoding="utf-8",
    )
    (conf_dir / "recorder.conf").write_text(
        "[program:video-recording]\nautostart=true\nautorestart=true\n",
        encoding="utf-8",
    )
    assert _run_unused_programs_block(conf_dir, tmp_path) == "1"
    selenium = (conf_dir / "selenium.conf").read_text(encoding="utf-8")
    assert selenium == (
        "[program:novnc]\nautostart=true\n\n"
        "[program:selenium-standalone]\nautostart=false\nautorestart=false\n"
    )
    recorder = (conf_dir / "recorder.conf").read_text(encoding="utf-8")
    assert recorder == "[program:video-recording]\nautostart=false\nautorestart=true\n"


def test_entrypoint_waits_for_the_grid_when_the_image_changed(tmp_path: Path) -> None:
    conf_dir = tmp_path / "conf.d"
    conf_dir.mkdir()
    (conf_dir / "selenium.conf").write_text(
        "[program:grid]\nautostart=true\n", encoding="utf-8"
    )
    assert _run_unused_programs_block(conf_dir, tmp_path) == ""
    assert 'if [ -z "${_grid_off}" ] && command -v curl' in ENTRYPOINT.read_text(
        encoding="utf-8"
    )
