.section .text
.align 2
.set noreorder
.set nomacro
.set noat

.global sub_00015688
.type sub_00015688, @function
sub_00015688:
    addiu $sp, $sp, -48
    slti $v0, $a0, 3
    sw $s0, 32($sp)
    addu $s0, $a0, $zero
    bnez $v0, sub_000156b4
    sw $ra, 36($sp)
    lw $ra, 36($sp)
    lw $s0, 32($sp)
    addu $v0, $zero, $zero
    jr $ra
    addiu $sp, $sp, 48
.size sub_00015688, 0x28

.extern sub_000156b4

.global sub_000156b4
.type sub_000156b4, @function
sub_000156b4:
    jal 0x1b574c
    nop
.size sub_000156b4, .-sub_000156b4

.set reorder
.set macro
.set at