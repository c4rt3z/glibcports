pkgname = "rustup"
pkgver = "1.29.2"
pkgrel = 0
build_style = "cargo"
make_build_args = [
    "--no-default-features",
    "--features",
    "reqwest-rustls-tls,no-self-update",
    "--bin",
    "rustup-init",
]
make_check_args = [
    "--features",
    "test",
]
hostmakedepends = ["cargo-auditable", "pkgconf", "zstd-devel"]
makedepends = ["rust-std"]
checkdepends = ["curl-devel", "openssl3-devel"]
depends = ["llvm-libgcc-devel"]
pkgdesc = "Rust toolchain manager"
license = "MIT OR Apache-2.0"
url = "https://rustup.rs"
source = [
    f"https://github.com/rust-lang/rustup/archive/refs/tags/{pkgver}.tar.gz"
]
sha256 = ["ba43980f0651730631174635a0e7764831e810be08a06ae53f9c0620caef019d"]
# check: needs a different configuration to what we build with, and fails to build
# cross: uses host binary to generate completions
# lintcomp: completion 'rustup' has no matching command
options = ["!check", "!cross", "!lintcomp"]


def post_build(self):
    # required so that can be invoked as rustup
    self.ln_s(f"target/{self.profile.triplet}/release/rustup-init", "rustup")

    for shell in ["bash", "fish", "zsh"]:
        with open(self.cwd / f"rustup.{shell}", "w") as outf:
            self.do(
                "./rustup",
                "completions",
                shell,
                stdout=outf,
            )


def install(self):
    self.install_bin(f"target/{self.profile.triplet}/release/rustup-init")
    self.install_license("LICENSE-MIT")
    for shell in ["bash", "fish", "zsh"]:
        self.install_completion(f"rustup.{shell}", shell)
