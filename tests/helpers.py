import xml.etree.ElementTree as ET

NS = {
    's': 'http://www.w3.org/2003/05/soap-envelope',
    'tt': 'http://www.onvif.org/ver10/schema',
    'tds': 'http://www.onvif.org/ver10/device/wsdl',
    'trt': 'http://www.onvif.org/ver10/media/wsdl',
    'tptz': 'http://www.onvif.org/ver20/ptz/wsdl',
    'timg': 'http://www.onvif.org/ver20/imaging/wsdl',
    'tmd': 'http://www.onvif.org/ver10/deviceIO/wsdl',
    'wsnt': 'http://docs.oasis-open.org/wsn/b-2',
    'tet': 'http://www.onvif.org/ver10/events/wsdl',
}


def parse(resp):
    """Parse a Flask response as XML (fails the test if not well-formed)."""
    return ET.fromstring(resp.data)


def body_child(resp):
    root = parse(resp)
    body = root.find('s:Body', NS)
    assert body is not None, resp.data
    return list(body)[0]
