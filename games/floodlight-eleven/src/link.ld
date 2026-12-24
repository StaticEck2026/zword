OUTPUT_ARCH(m68k)
SECTIONS {
  .text 0 : { *(.vectors) *(.text*) *(.rodata*) . = ALIGN(4); _data_rom = .; }
  .data 0xFF0000 : AT(_data_rom) { _data = .; *(.data*) . = ALIGN(4); _edata = .; }
  .bss : { *(.bss*) *(COMMON) . = ALIGN(4); _ebss = .; }
  _romend = _data_rom + SIZEOF(.data);
  /DISCARD/ : { *(.comment) *(.eh_frame*) *(.note*) }
}
ASSERT(_ebss < 0xFFF800, "out of RAM")
