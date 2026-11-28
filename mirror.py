"""Mirrors <!-- the maker -->'s Unity package into this repo's releases, for the RiseOn UPM registry.

<!-- Where the maker publishes its versions, and which of them are mirrored. -->
Each version gets a release named after it, holding one "<package name>-<version>.tgz" per package; an asset already
there is never uploaded again.

    python mirror.py      # needs GH_TOKEN and GITHUB_REPOSITORY, as the workflow sets them
"""
import json, os, subprocess, tempfile, urllib.error, urllib.request


def fetch(url, api=False):
    """The body of a GET; api=True authenticates to GitHub's API, whose anonymous limit is 60 calls an hour."""
    headers = {"User-Agent": "riseon-mirror"}
    if api:
        headers["Authorization"] = "Bearer " + os.environ["GH_TOKEN"]
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=600) as response:
        return response.read()


def gh(*args, check=True):
    return subprocess.run(["gh", *args, "-R", os.environ["GITHUB_REPOSITORY"]], check=check, capture_output=True, text=True)


def packages():
    """
    Yields (name, version, title, notes, read) for each package of each version the maker serves: name and version as
    the package's own package.json gives them, title and notes for a release made for that version, and read(), which
    returns the package as a UPM tarball (its files under "package/") or None when the maker serves none.
    """
    raise NotImplementedError("list the maker's versions here")


def publish(name, version, title, notes, read):
    asset = f"{name}-{version}.tgz"
    view = gh("release", "view", version, "--json", "assets", check=False)
    if view.returncode == 0 and any(each["name"] == asset for each in json.loads(view.stdout)["assets"]):
        return

    data = read()
    if data is None:
        print(f"{asset}: the maker serves no tarball for it")
        return

    with tempfile.TemporaryDirectory() as temp:
        path = os.path.join(temp, asset)
        with open(path, "wb") as file:
            file.write(data)
        if view.returncode != 0:
            gh("release", "create", version, path, "--title", title, "--notes", notes)
        else:
            # A run that failed after creating the release left it without this file.
            gh("release", "upload", version, path, "--clobber")
    print("mirrored", asset, flush=True)


def main():
    for package in packages():
        publish(*package)


if __name__ == "__main__":
    main()
