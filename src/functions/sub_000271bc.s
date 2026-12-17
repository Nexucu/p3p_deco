.section .text
.align 2
.set noreorder
.set nomacro
.set noat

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

.extern sub_00027204
.extern sub_00027220
.extern sub_000271ec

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

.set reorder
.set macro
.set at