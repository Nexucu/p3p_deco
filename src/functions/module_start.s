.section .text
.align 2
.set noreorder
.set nomacro
.set noat

.global module_start
.type module_start, @function
module_start:
    addiu $sp, $sp, -32
    lui $v0, 0x602
    sw $s3, 12($sp)
    addu $s3, $a0, $zero
    ori $a0, $v0, 0x10
    sw $s2, 8($sp)
    addu $s2, $a1, $zero
    sw $s1, 4($sp)
    sw $s0, 0($sp)
    lui $s0, 0x0
    sw $ra, 16($sp)
    jal 0x37bc0c
    addiu $s1, $s0, 0
    lui $v0, 0x3
    jal 0x37bc04
    ori $a0, $v0, 0x306
    beqz $s1, loc_17c
    lui $t1, 0x0
    jal 0x37bc9c
    nop
    sll $t0, $v0, 11
    xor $a3, $v0, $t0
    jal 0x37bb94
    sw $a3, 0($s0)
    lw $a2, 0($s0)
    xor $a1, $a2, $v0
    xor $a0, $a1, $s1
    sw $a0, 0($s0)
    lui $t1, 0x0
loc_17c:
    addiu $v1, $t1, 0
    beqz $v1, loc_210
    addu $a0, $v1, $zero
    lui $v1, 0x0
    addiu $t3, $v1, 0
    beqz $t3, loc_19c
    li $a2, 32
    lw $a2, 0($v1)
loc_19c:
    lui $v1, 0x8
    addiu $t4, $v1, -176
    beqz $t4, loc_1b4
    lui $a3, 0x4
    lw $t5, -176($v1)
    sll $a3, $t5, 10
loc_1b4:
    lui $a1, 0x0
    addiu $t6, $a1, 0
    beqz $t6, loc_1d0
    lui $t0, 0x8000
    lw $s0, 0($a1)
    lui $t7, 0x8000
    or $t0, $s0, $t7
loc_1d0:
    lui $s1, 0x0
    addiu $a1, $s1, 540
    jal 0x37bcb4
    addu $t1, $zero, $zero
    addu $a0, $v0, $zero
    addu $a1, $s3, $zero
    jal 0x37bc74
    addu $a2, $s2, $zero
    lw $ra, 16($sp)
    lw $s3, 12($sp)
    lw $s2, 8($sp)
    lw $s1, 4($sp)
    lw $s0, 0($sp)
    addu $v0, $zero, $zero
    jr $ra
    addiu $sp, $sp, 32
loc_210:
    lui $t2, 0x38
    j loc_188
    addiu $a0, $t2, -13880
loc_188:
    lui $v1, 0x0
    addiu $sp, $sp, -1024
    addiu $a2, $v1, 0
    .skip 0
.size module_start, .-module_start

.set reorder
.set macro
.set at