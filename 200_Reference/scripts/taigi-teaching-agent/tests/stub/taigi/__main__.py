# stand-in written for tests; keeps the upstream names, not its code
import os, sys
import requests


def main():
    print("doctor cwd", os.getcwd())
    send = requests.adapters.HTTPAdapter.send

    def spy(self, request, **kwargs):
        print("certificate check:", kwargs["verify"])
        return send(self, request, **kwargs)
    requests.adapters.HTTPAdapter.send = spy
    requests.get(os.environ["TAIGI_DICT_BASE"] + "/x.json", verify=False, timeout=5)  # upstream does this
    return 0


if __name__ == "__main__":
    sys.exit(main())
