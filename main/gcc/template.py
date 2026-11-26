pkgname = "gcc"
pkgver = "16.2.0"
_bver = pkgver
_mnver = _bver[0 : _bver.rfind(".")]
_trip = self.profile.triplet
pkgrel = 1
build_style = "gnu_configure"
configure_args = [
    "--disable-cet",
    "--disable-fixed-point",
    "--disable-nls",
    "--disable-libssp",
    "--disable-libstdcxx-pch",
    "--disable-libquadmath",
    "--disable-libquadmath-support",
    "--disable-multilib",
    "--disable-symvers",
    "--disable-target-libiberty",
    "--disable-vtable-verify",
    "--disable-werror",
    "--enable-checking=release",
    "--enable-__cxa_atexit",
    "--enable-default-pie",
    "--enable-default-ssp",
    "--enable-languages=c,c++,objc,fortran",
    "--enable-linker-build-id",
    "--with-matchpd-partitions=32",
    "--enable-plugins",
    "--enable-shared",
    "--enable-threads",
    "--enable-tls",
    "--with-bugurl=https://github.com/chimera-linux/cports/issues",
    f"--with-pkgversion=Chimera {pkgver}",
    "--with-gnu-as",
    "--with-gnu-ld",
    "--with-linker-hash-style=gnu",
    f"--with-gxx-include-dir=/usr/include/c++/{_bver}",
]
configure_gen = []
hostmakedepends = [
    f"binutils-{self.profile.arch}",
    "bison",
    "flex",
    "gawk",
    "perl",
    "texinfo",
]
makedepends = [
    "zstd-devel",
]
depends = [
    f"binutils-{self.profile.arch}",
]
pkgdesc = "GNU Compiler Collection"
license = "GPL-3.0-or-later"
url = "https://gcc.gnu.org"
source = f"$(GNU_SITE)/gcc/gcc-{pkgver}/gcc-{pkgver}.tar.xz"
source_paths = ["."]
sha256 = "e6738e29597f733270731aa90600f37ffdc045079dfc27ec7e8192cc81085c3e"

if self.stage == 0:
    source += [
        "https://gmplib.org/download/gmp/gmp-6.3.0.tar.xz",
        "$(GNU_SITE)/mpc/mpc-1.4.1.tar.xz",
        "https://www.mpfr.org/mpfr-4.2.2/mpfr-4.2.2.tar.xz",
    ]
    source_paths += ["gmp", "mpc", "mpfr"]
    sha256 += [
        "a3c2b80201b89e68616f4ad30bc66aee4927c3ce50e33929ca819d5c43538898",
        "91204cd32f164bd3b7c992d4a6a8ce6519511aadab30f78b6982d0bf8d73e931",
        "b67ba0383ef7e8a8563734e2e889ef5ec3c3b898a01d00fa0a6869ad81c6ce01",
    ]
hardening = ["!int", "!format", "!var-init"]
# no tests to run
options = ["!check", "!lto", "!relr", "!cross", "!scanshlibs"]

if self.stage > 0:
    makedepends += [
        "gmp-devel",
        "isl-devel",
        "mpc-devel",
        "mpfr-devel",
        "zlib-ng-compat-devel",
    ]

if self.stage == 0:
    # stop those being pulled in from the host
    configure_args += [
        "--without-isl",
        "--without-zstd",
        "--disable-libsanitizer",
    ]
else:
    configure_args += [
        "--with-gmp",
        "--with-isl",
        "--with-mpc",
        "--with-mpfr",
        "--with-system-zlib",
        "--with-zstd",
    ]

# we cannot use clang, gcc expects binutils; during stage 0 we use the
# host tools, once we are in the buildroot use the prefixed ones
if self.stage > 0:
    tools = {
        "AS": "as",
        "LD": "ld.bfd",
        "OBJDUMP": "gobjdump",
    }

nopie_files = [
    "usr/bin/*",
    f"usr/lib/gcc/{_trip}/{_mnver}/*",
    f"usr/lib/gcc/{_trip}/{_mnver}/plugin/*",
]

match self.profile.arch:
    case "aarch64":
        configure_args += [
            "--with-arch=armv8-a",
            "--with-abi=lp64",
        ]
    case "armv7":
        configure_args += [
            "--with-arch=armv7-a",
            "--with-tune=generic-armv7-a",
            "--with-fpu=vfpv3-d16",
            "--with-float=hard",
            "--with-abi=aapcs-linux",
            "--with-mode=thumb",
        ]
    case "ppc64":
        configure_args += [
            "--with-abi=elfv2",
            "--enable-secureplt",
            "--disable-decimal-float",
        ]
    case "ppc64le":
        configure_args += [
            "--with-abi=elfv2",
            "--enable-secureplt",
            "--disable-decimal-float",
        ]
    case "ppc":
        configure_args += [
            "--enable-secureplt",
            "--disable-decimal-float",
        ]
    case "riscv64":
        configure_args += [
            "--with-arch=rv64gc",
            "--with-abi=lp64d",
        ]
    case "loongarch64":
        configure_args += [
            "--with-arch=la64v1.0",
            "--with-abi=lp64d",
        ]


def init_configure(self):
    cfl = self.get_cflags(shell=True)
    cxfl = self.get_cxxflags(shell=True)
    ldfl = self.get_ldflags(shell=True)
    self.env["AWK"] = "gawk"
    self.env["CFLAGS_FOR_TARGET"] = cfl
    self.env["CXXFLAGS_FOR_TARGET"] = cxfl
    self.env["LDFLAGS_FOR_TARGET"] = ldfl
    self.env["BOOT_CFLAGS"] = cfl
    self.env["BOOT_CXXFLAGS"] = cxfl
    self.env["BOOT_LDFLAGS"] = ldfl


def post_install(self):
    # version symlink
    self.rename(f"usr/lib/gcc/{_trip}/{_bver}", f"{_mnver}")

    # posix plain C name
    self.install_link("usr/bin/cc", "gcc")

    # hardlinks -> recreate as symlinks so 001_hardlinks passes
    for f in ["g++", "gcc", "gcc-ar", "gcc-nm", "gcc-ranlib"]:
        self.uninstall(f"usr/bin/{_trip}-{f}")
        self.install_link(f"usr/bin/{_trip}-{f}", f)
    self.uninstall(f"usr/bin/{_trip}-gcc")
    self.uninstall(f"usr/bin/{_trip}-gcc-{_bver}")
    self.install_link(f"usr/bin/{_trip}-gcc-{_bver}", "gcc")
    self.install_link(f"usr/bin/{_trip}-gcc", f"{_trip}-gcc-{_bver}")
    # c++ is hardlinked to g++ by GCC; break it
    self.uninstall("usr/bin/c++")
    self.uninstall(f"usr/bin/{_trip}-c++")
    self.install_link("usr/bin/c++", "g++")
    self.install_link(f"usr/bin/{_trip}-c++", "g++")
    # gfortran is hardlinked with its triplet alias
    self.uninstall(f"usr/bin/{_trip}-gfortran")
    # lto plugin symlink
    self.install_dir("usr/lib/bfd-plugins")
    self.install_link(
        "usr/lib/bfd-plugins/liblto_plugin.so",
        f"../gcc/{_trip}/{_bver}/liblto_plugin.so",
    )
    self.install_link(f"usr/lib/gcc/{_trip}/{_bver}", _mnver)


@subpackage("gcc-libs")
def _(self):
    self.subdesc = "libraries"
    if self.stage == 0:
        # 0:14:15.524 =>   SONAME: libc.so.6 (unknown provider)
        # 0:14:15.530 =>   SONAME: ld-linux-x86-64.so.2 (unknown provider)
        self.options += ["!scanrundeps"]

    return [
        f"usr/lib/gcc/{_trip}/{_mnver}/libgcc*.a",
        "?usr/lib/libatomic.a",
        "?usr/lib/libatomic.so*",
        "?usr/lib/libgcc_s.so*",
    ]


@subpackage("libstdc++")
def _(self):
    self.subdesc = "C++ standard library"
    if self.stage == 0:
        # 0:00:02.934 =>   SONAME: libm.so.6 (unknown provider)
        # 
        # 0:00:02.940 =>   SONAME: libc.so.6 (unknown provider)
        # 0:00:02.946 =>   SONAME: ld-linux-x86-64.so.2 (unknown provider)
        self.options += ["!scanrundeps"]

    return ["usr/lib/libstdc++*", "usr/lib/libsupc++.*"]


@subpackage("libstdc++-devel")
def _(self):
    self.subdesc = "C++ standard library dev"
    return ["usr/include/c++"]


@subpackage("gcc-gomp-devel")
def _(self):
    self.subdesc = "OpenMP develpment files"
    return [
        f"usr/lib/gcc/{_trip}/{_mnver}/include/omp.h",
        "usr/lib/libgomp.so",
        "usr/lib/libgomp.a",
        "usr/lib/libgomp.spec",
        "usr/share/info/libgomp.info",
    ]


@subpackage("gcc-gomp-libs")
def _(self):
    self.subdesc = "OpenMP runtime"
    if self.stage == 0:
        self.options += ["!scanrundeps"]
    return ["usr/lib/libgomp.so.*"]


@subpackage("gcc-itm-devel")
def _(self):
    self.subdesc = "transactional memory lib development files"
    return [
        "usr/lib/libitm.so",
        "usr/lib/libitm.a",
        "usr/lib/libitm.spec",
        "usr/share/info/libitm.info",
    ]


@subpackage("gcc-itm-libs")
def _(self):
    self.subdesc = "transactional memory library"
    if self.stage == 0:
        self.options += ["!scanrundeps"]
    return ["usr/lib/libitm.so.*"]


@subpackage("gcc-fortran")
def _(self):
    self.subdesc = "Fortran frontend"
    self.depends = [self.parent]
    self.nopie_files = [
        "usr/bin/gfortran",
        f"usr/lib/gcc/{_trip}/{_mnver}/f951",
    ]
    return [
        "usr/bin/gfortran",
        "usr/lib/libgfortran.spec",
        "usr/lib/libgfortran.a",
        "usr/lib/libgfortran.so",
        f"usr/lib/gcc/{_trip}/{_mnver}/f951",
        f"usr/lib/gcc/{_trip}/{_mnver}/libcaf_single.a",
        f"usr/lib/gcc/{_trip}/{_mnver}/finclude",
        "usr/share/info/gfortran.info",
        "usr/share/man/man1/gfortran.1",
    ]


@subpackage("gcc-objc")
def _(self):
    self.subdesc = "Objective-C"
    self.depends = [self.parent]
    self.nopie_files = [
        f"usr/lib/gcc/{_trip}/{_mnver}/cc1obj",
    ]
    return [
        "usr/lib/libobjc.a",
        "usr/lib/libobjc.so",
        f"usr/lib/gcc/{_trip}/{_mnver}/include/objc",
        f"usr/lib/gcc/{_trip}/{_mnver}/cc1obj",
    ]


@subpackage("gcc-fortran-libs")
def _(self):
    self.subdesc = "Fortran runtime library"
    return ["usr/lib/libgfortran.so.*"]


@subpackage("gcc-objc-libs")
def _(self):
    self.subdesc = "Objective-C runtime library"
    return ["usr/lib/libobjc.so.*"]
