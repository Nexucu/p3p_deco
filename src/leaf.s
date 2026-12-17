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

.global sub_000156b4
.type sub_000156b4, @function
sub_000156b4:
    jal 0x1b574c
    nop
.size sub_000156b4, .-sub_000156b4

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

.global sub_0001a714
.type sub_0001a714, @function
sub_0001a714:
    addiu $sp, $sp, -16
    sw $s0, 0($sp)
    lui $s0, 0x8
    lui $a0, 0x3a
    sw $ra, 4($sp)
    addiu $a0, $a0, -32180
    lw $v0, 25572($s0)
    beqz $v0, sub_0001a748
    li $a1, 277
    lw $ra, 4($sp)
    lw $s0, 0($sp)
    jr $ra
    addiu $sp, $sp, 16
.size sub_0001a714, 0x30

.extern sub_0001a748

.global sub_0001a748
.type sub_0001a748, @function
sub_0001a748:
    jal 0x2986f0
    nop
    lw $v0, 25572($s0)
    .skip 0
.size sub_0001a748, .-sub_0001a748

.global sub_000271bc
.type sub_000271bc, @function
sub_000271bc:
    addiu $sp, $sp, -16
    li $v0, 1
    beq $a1, $v0, sub_00027204
    sw $ra, 0($sp)
    li $v0, 2
    beql $a1, $v0, sub_00027220
    lw $a0, 0($a0)
    beqz $a1, sub_000271ec
    lw $ra, 0($sp)
    addu $v0, $zero, $zero
    jr $ra
    addiu $sp, $sp, 16
.size sub_000271bc, 0x2c

.global sub_000271ec
.type sub_000271ec, @function
sub_000271ec:
    jal 0x180fb0
    lw $a0, 0($a0)
    lw $ra, 0($sp)
    addu $v0, $zero, $zero
    jr $ra
    addiu $sp, $sp, 16
.size sub_000271ec, .-sub_000271ec

.global sub_00027204
.type sub_00027204, @function
sub_00027204:
    lw $a0, 0($a0)
    jal 0x180fb0
    li $a1, 2
    lw $ra, 0($sp)
    addu $v0, $zero, $zero
    jr $ra
    addiu $sp, $sp, 16
.size sub_00027204, .-sub_00027204

.global sub_00027220
.type sub_00027220, @function
sub_00027220:
    jal 0x180fb0
    li $a1, 1
    lw $ra, 0($sp)
    addu $v0, $zero, $zero
    jr $ra
    addiu $sp, $sp, 16
.size sub_00027220, .-sub_00027220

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

.global sub_0002e688
.type sub_0002e688, @function
sub_0002e688:
    addiu $sp, $sp, -16
    addu $v0, $zero, $zero
    sw $v1, 0($sp)
    lbu $a0, 0($sp)
    lbu $a1, 1($sp)
    lbu $a2, 2($sp)
    lbu $v1, 3($sp)
    ins $v0, $a0, 0, 8
    ins $v0, $a1, 8, 8
    ins $v0, $a2, 16, 8
    ins $v0, $v1, 24, 8
    jr $ra
    addiu $sp, $sp, 16
.size sub_0002e688, 0x30

.set reorder
.set macro
.set at