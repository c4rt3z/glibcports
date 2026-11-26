pkgname = "fmt"
pkgver = "12.1.0"
pkgrel = 1
build_style = "cmake"

configure_args = [
    "-DBUILD_SHARED_LIBS=ON",
]

hostmakedepends = [
    "cmake",
    "ninja",
    "pkgconf",
    "python",
]

pkgdesc = "Formatting library for C++"
license = "MIT"
url = "https://fmt.dev/latest/index.html"
source = (
    f"https://github.com/fmtlib/fmt/releases/download/{pkgver}/fmt-{pkgver}.zip"
)
sha256 = "695fd197fa5aff8fc67b5f2bbc110490a875cdf7a41686ac8512fb480fa8ada7"
# check disabled, some of the tests rely on libunwind from LLVM
options = ["!check"]
# CFI: test failures
hardening = ["vis", "!cfi"]


def post_install(self):
    self.install_license("LICENSE")


@subpackage("fmt-devel")
def _(self):
    return self.default_devel()
