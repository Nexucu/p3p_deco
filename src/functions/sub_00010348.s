.section .text
.align 2
.set noreorder
.set nomacro
.set noat

.global sub_00010348
.type sub_00010348, @function
sub_00010348:
    addiu $sp, $sp, -16
    sw $s0, 0($sp)
    addu $s0, $a0, $zero
    lui $a0, 0x3a
    sw $ra, 4($sp)
    addiu $a0, $a0, -32580
    beqz $s0, sub_0001037c
    li $a1, 1985
    lw $v0, 44($s0)
    lw $ra, 4($sp)
    lw $s0, 0($sp)
    jr $ra
    addiu $sp, $sp, 16
.size sub_00010348, .-sub_00010348

.extern sub_0001037c

.set reorder
.set macro
.set at