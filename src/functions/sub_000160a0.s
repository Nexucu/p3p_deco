.section .text
.align 2
.set noreorder
.set nomacro
.set noat

.global sub_000160a0
.type sub_000160a0, @function
sub_000160a0:
    addiu $sp, $sp, -16
    sll $v0, $a0, 1
    sltiu $a0, $a0, 7
    addu $t0, $v0, $sp
    sw $a1, 0($sp)
    addu $v0, $zero, $zero
    sw $a2, 4($sp)
    sw $v1, 8($sp)
    beqz $a0, 1f
    sh $a3, 12($sp)
    lhu $v0, 0($t0)
1:
    jr $ra
    nop
.size sub_000160a0, 0x30

.set reorder
.set macro
.set at