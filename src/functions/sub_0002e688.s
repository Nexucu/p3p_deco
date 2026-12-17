.section .text
.align 2
.set noreorder
.set nomacro
.set noat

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