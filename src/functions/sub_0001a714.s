.section .text
.align 2
.set noreorder
.set nomacro
.set noat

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

.set reorder
.set macro
.set at