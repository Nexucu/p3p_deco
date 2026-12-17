.section .text
.align 2
.set noreorder
.set nomacro
.set noat

.global sub_00028e0c
.type sub_00028e0c, @function
sub_00028e0c:
    addiu $sp, $sp, -16
    sw $s0, 0($sp)
    li $v1, 1
    sw $ra, 4($sp)
    lhu $v0, 0($a0)
    andi $v0, $v0, 0x1
    bnez $v0, sub_00028e40
    addu $s0, $a0, $zero
    lw $ra, 4($sp)
    lw $s0, 0($sp)
    addu $v0, $v1, $zero
    jr $ra
    addiu $sp, $sp, 16
.size sub_00028e0c, 0x30

.extern sub_00028e40
.extern sub_00028e2c

.global sub_00028e40
.type sub_00028e40, @function
sub_00028e40:
    lw $v1, 176($a0)
    lw $v0, 4($v1)
    jalr $v0
    lw $a0, 12($a0)
    beqz $v0, sub_00028e2c
    addu $v1, $zero, $zero
    lhu $v0, 0($s0)
    .skip 0
.size sub_00028e40, .-sub_00028e40

.global sub_00028e2c
.type sub_00028e2c, @function
sub_00028e2c:
    .skip 0
.size sub_00028e2c, .-sub_00028e2c

.set reorder
.set macro
.set at