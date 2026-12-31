/*
 * nRF52840 linker script compatible with Adafruit / nice!nano S140 UF2 bootloader.
 * App FLASH origin: 0x00026000 (792 KB, leaving SoftDevice S140 & bootloader intact).
 * App RAM origin:   0x20006000 (232 KB, leaving SoftDevice / bootloader RAM intact).
 */

MEMORY
{
    FLASH (rx)  : ORIGIN = 0x00026000, LENGTH = 0x000C6000
    RAM   (rwx) : ORIGIN = 0x20006000, LENGTH = 0x0003A000
}

ENTRY(Reset_Handler)

SECTIONS
{
    .text :
    {
        KEEP(*(.isr_vector))
        *(.text*)
        *(.rodata*)
        . = ALIGN(4);
        _etext = .;
    } > FLASH

    .data : AT(_etext)
    {
        . = ALIGN(4);
        _sdata = .;
        *(.data*)
        . = ALIGN(4);
        _edata = .;
    } > RAM

    _sidata = LOADADDR(.data);

    .bss :
    {
        . = ALIGN(4);
        _sbss = .;
        *(.bss*)
        *(COMMON)
        . = ALIGN(4);
        _ebss = .;
    } > RAM

    _estack = ORIGIN(RAM) + LENGTH(RAM);
}
