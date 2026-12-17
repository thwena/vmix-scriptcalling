"""Local vMix HTTP API."""
import xml.etree.ElementTree as ET
from aiohttp import ClientTimeout
from yarl import URL

class VmixAPI:
    def __init__(self, session, host, port):
        self.session = session
        self.url = URL.build(scheme="http", host=host, port=port, path="/api/")

    async def request(self, params=None):
        async with self.session.get(self.url, params=params, timeout=ClientTimeout(total=5), allow_redirects=False) as response:
            if response.status != 200:
                raw = await response.content.read(4096)
                detail = " ".join(raw.decode("utf-8", errors="replace").split())[:500]
                message = f"vMix HTTP {response.status}"
                if detail:
                    message += f": {detail}"
                raise RuntimeError(message)
            return await response.text()

    async def state(self):
        root = ET.fromstring(await self.request())
        if root.tag != "vmix":
            raise ValueError("Not a vMix API response")
        return {"inputs": [dict(i.attrib) for i in root.findall("./inputs/input")], **{k: root.findtext(k) for k in ("active","preview","recording","streaming","external","version")}}

    async def command(self, function, **params):
        return await self.request({"Function": function, **params})
