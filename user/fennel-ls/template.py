pkgname = "fennel-ls"
pkgver = "0.2.4"
pkgrel = 0
build_style = "makefile"
make_build_args = ["LUA=lua5.4"]
make_check_target = "test"
hostmakedepends = ["lua5.4"]
depends = ["lua5.4"]
pkgdesc = "Language server for Fennel"
license = "MIT"
url = "https://git.sr.ht/~xerool/fennel-ls"
source = f"{url}/archive/0.2.4.tar.gz"
sha256 = "d50a48e2c65e84c87694cf7fd142ffcfc3a573567a1610a0b1accb97930ee2d5"


def post_install(self):
    self.install_license("LICENSE")
