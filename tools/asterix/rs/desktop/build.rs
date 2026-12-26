fn main() {
    // SDL asks Windows for its registry; the linker has to be told where that is
    if std::env::var("CARGO_CFG_TARGET_OS").as_deref() == Ok("windows") {
        println!("cargo:rustc-link-arg=-ladvapi32");
        println!("cargo:rustc-link-arg=-static-libgcc");
    }
}
