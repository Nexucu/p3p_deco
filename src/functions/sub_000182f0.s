.section .text
.align 2
.set noreorder
.set nomacro
.set noat

.global sub_000182f0
.type sub_000182f0, @function
sub_000182f0:
    addiu $sp, $sp, -32
    sw $ra, 24($sp)
    sw $s1, 20($sp)
    sw $s0, 16($sp)
    lw $s0, 56($a0)
    lw $v1, 0($s0)
    beqz $v1, sub_00018334
    lui $s1, 0x3a
    li $v0, 1
    beql $v1, $v0, sub_00018368
    lw $a0, 4($s0)
    lw $ra, 24($sp)
    lw $s1, 20($sp)
    lw $s0, 16($sp)
    addu $v0, $zero, $zero
    jr $ra
    addiu $sp, $sp, 32
.size sub_000182f0, 0x40

.extern sub_00018334
.extern sub_00018368
.extern sub_000183bc

.global sub_00018334
.type sub_00018334, @function
sub_00018334:
    addiu $a0, $s1, -32400
    jal 0x29e2e8
    move $a1, $sp
    bnez $v0, sub_00018358
    sw $v0, 12($s0)
    addiu $a0, $s1, -32400
    jal 0x29d954
    move $a1, $zero
    sw $v0, 4($s0)
sub_00018358:
    lw $v0, 0($s0)
    addiu $v0, $v0, 1
    sw $v0, 0($s0)
    lw $a0, 4($s0)
    bnez $a0, sub_000183bc
    nop
.size sub_00018334, .-sub_00018334

.global sub_00018368
.type sub_00018368, @function
sub_00018368:
    .skip 0
.size sub_00018368, .-sub_00018368

.global sub_000183bc
.type sub_000183bc, @function
sub_000183bc:
    .skip 0
.size sub_000183bc, .-sub_000183bc

.set reorder
.set macro
.set at