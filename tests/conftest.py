"""Shared fixtures for the reportedMac test.

`app.config` is replaced before anything imports it so DATA_DIR (state file)
lives in a temp dir instead of the repo's data/ directory.
"""

import base64
import os
import sys
import tempfile
import types

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

_TMP = tempfile.mkdtemp(prefix="reported-mac-tests-")


def _install_fake_config():
    """Exec the real config.py with __file__ under a temp root, so its
    os.makedirs(DATA_DIR) and constants all point at the temp dir."""
    if 'app.config' in sys.modules:
        return
    import app  # namespace package
    src_path = os.path.join(ROOT, 'app', 'config.py')
    fake_file = os.path.join(_TMP, 'app', 'config.py')
    os.makedirs(os.path.dirname(fake_file), exist_ok=True)
    mod = types.ModuleType('app.config')
    mod.__file__ = fake_file
    mod.__package__ = 'app'
    with open(src_path, 'r', encoding='utf-8') as f:
        code = compile(f.read(), src_path, 'exec')
    exec(code, mod.__dict__)
    sys.modules['app.config'] = mod
    app.config = mod


_install_fake_config()


AUTH = {"Authorization": "Basic " + base64.b64encode(b"onvifuser:onvifpass").decode()}


def soap(op_xml, ns='xmlns:tds="http://www.onvif.org/ver10/device/wsdl"'):
    return ('<?xml version="1.0" encoding="UTF-8"?><s:Envelope xmlns:s="http://www.w3.org/2003/05/soap-envelope" '
            f'xmlns:tt="http://www.onvif.org/ver10/schema" {ns}><s:Header/><s:Body>{op_xml}</s:Body></s:Envelope>')


class OnvifClient:
    """Flask test client wrapper for one virtual camera's ONVIF app."""

    def __init__(self, cam):
        from app.onvif_service import ONVIFService
        self.cam = cam
        self.service = ONVIFService(cam)
        self.app = self.service.create_app()
        self.client = self.app.test_client()

    def post(self, path, op_xml, ns='xmlns:tds="http://www.onvif.org/ver10/device/wsdl"'):
        return self.client.post(path, data=soap(op_xml, ns), headers=AUTH,
                                content_type='application/soap+xml')

    def device(self, op_xml):
        return self.post('/onvif/device_service', op_xml)


@pytest.fixture
def onvif_client():
    return OnvifClient
