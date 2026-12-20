@ HKBoot entry: a branch over the image header, which pack.py fills, then a stack and a zeroed .bss.
    .section .text.start, "ax"
    .global _start
_start:
    b reset
    .space 36
reset:
    ldr sp, =0x40800000
    ldr r0, =__bss_start
    ldr r1, =__bss_end
    mov r2, #0
1:  cmp r0, r1
    strlo r2, [r0], #4
    blo 1b
    bl main
2:  wfi
    b 2b
