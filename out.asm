.data
nl: .asciiz "\n"
var_i: .word 0
var_sum: .word 0

.text
.globl main
main:
    li $t0, 0
    sw $t0, var_i
    li $t0, 0
    sw $t0, var_sum
while_start_1:
    lw $t0, var_i
    addi $sp, $sp, -4
    sw $t0, 0($sp)
    li $t0, 5
    lw $t1, 0($sp)
    addi $sp, $sp, 4
    slt $t0, $t1, $t0
    beq $t0, $zero, while_end_2
    lw $t0, var_sum
    addi $sp, $sp, -4
    sw $t0, 0($sp)
    lw $t0, var_i
    lw $t1, 0($sp)
    addi $sp, $sp, 4
    add $t0, $t1, $t0
    sw $t0, var_sum
    lw $t0, var_i
    addi $sp, $sp, -4
    sw $t0, 0($sp)
    li $t0, 1
    lw $t1, 0($sp)
    addi $sp, $sp, 4
    add $t0, $t1, $t0
    sw $t0, var_i
    j while_start_1
while_end_2:
    lw $t0, var_sum
    addi $sp, $sp, -4
    sw $t0, 0($sp)
    li $t0, 10
    lw $t1, 0($sp)
    addi $sp, $sp, 4
    seq $t0, $t1, $t0
    beq $t0, $zero, else_3
    lw $t0, var_sum
    move $a0, $t0
    li $v0, 1
    syscall
    la $a0, nl
    li $v0, 4
    syscall
    j endif_4
else_3:
    li $t0, 0
    move $a0, $t0
    li $v0, 1
    syscall
    la $a0, nl
    li $v0, 4
    syscall
endif_4:
    li $v0, 10
    syscall
