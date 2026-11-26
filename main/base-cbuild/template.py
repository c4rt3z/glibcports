pkgname = "base-cbuild"
pkgver = "0.1"
pkgrel = 36
build_style = "meta"
pkgdesc = "Core package set for cbuild containers"
license = "custom:meta"
url = "https://chimera-linux.org"

depends = [
    "glibc-devel",
    "libstdc++",
    "libstdc++-devel",
    "gcc",
    "gcc-libs",
    "binutils",
    "binutils-x86_64",
    "ncurses",
    "chimerautils-extra",
    "apk-tools",
    "gmake",
    "libarchive-progs",
    "fakeroot-core",
    self.with_pkgver("base-cbuild-progs"),
]
# cbuild adds this dependency on bootstrap packages
provides = ["bootstrap:cbuild=9999-r0"]
replaces = ["apk-tools"]
replaces_priority = 100

options = ["bootstrap", "brokenlinks", "!lint", "!lintstatic", "!strip"]

if self.stage > 0:
    depends += [
        "apk-tools-static-bin",
        "bc-gh",
        "resolvconf",
        "resolvconf-none",
        "tzdb",
    ]

if self.stage > 2:
    depends += ["ccache"]


def build(self):
    from cbuild.util import compiler

    self.cp(self.files_path / "cbuild-cross-cc.c", ".")

    cc = compiler.C(self)
    cc.invoke(["cbuild-cross-cc.c"], "cbuild-cross-cc")


def install(self):
    self.install_bin("cbuild-cross-cc")

    self.install_link("usr/bin/strip", "gstrip")
    self.install_link("usr/bin/ar", "gar")
    self.install_link("usr/bin/nm", "gnm")
    self.install_link("usr/bin/ranlib", "granlib")

    self.install_file(self.files_path / "config", "usr/lib/apk")


@subpackage("base-cbuild-progs")
def _(self):
    # make sure to use our wrapper symlinks
    self.replaces = ["binutils"]
    self.replaces_priority = 100
    self.options = ["!scancmd", "!strip", "!scanrundeps"]
    self.depends = ["binutils-x86_64"]
    return self.default_progs()
