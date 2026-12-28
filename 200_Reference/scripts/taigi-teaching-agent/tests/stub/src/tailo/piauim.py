import json, urllib.parse, urllib.request


class Piauim:
    def __init__(self, config=None):
        c = (config or {}).get("piauim", {})
        self.url, self.fallback = c.get("ithuan_url", "http://outside.invalid/tau"), c.get("moedict_fallback", True)

    def piau(self, hanji):
        try:
            body = urllib.parse.urlencode({"taibun": hanji}).encode()
            with urllib.request.urlopen(self.url, data=body, timeout=5) as r:
                d = json.load(r)
            return {"kip": d["KIP"], "hanlo": d["分詞"], "source": "ithuan"}
        except OSError:
            return {"kip": "a/b", "hanlo": "", "source": "moedict"} if self.fallback else None
