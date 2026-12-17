.section .text
.align 2
.set noreorder
.set nomacro

.global sub_00000518
.type sub_00000518, @function
sub_00000518:
    addiu $sp, $sp, -16
    sw $ra, 0($sp)
    jal sceKernelExitGame
    nop
    addu $v0, $zero, $zero
    lw $ra, 0($sp)
    jr $ra
    addiu $sp, $sp, 16
.size sub_00000518, .-sub_00000518

.global sub_000010d4
.type sub_000010d4, @function
sub_000010d4:
    addiu $sp, $sp, -16
    sw $ra, 0($sp)
    jal 0x1b574c
    nop
    lw $ra, 0($sp)
    j 0x1b5f04
.size sub_000010d4, .-sub_000010d4

.global sub_000010f0
.type sub_000010f0, @function
sub_000010f0:
    addiu $sp, $sp, -16
    sw $ra, 0($sp)
    jal 0x1b5ee8
    nop
    sltu $v0, $zero, $v0
    lw $ra, 0($sp)
    jr $ra
    addiu $sp, $sp, 16
.size sub_000010f0, .-sub_000010f0

.set reorder
.set macro