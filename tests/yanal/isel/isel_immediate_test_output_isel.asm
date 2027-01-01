.data
numbers: .space 20
i: .word 0
x: .word 0
y: .word 0
result: .word 0

.text
.globl main
main:
li $t0, 50
sw $t0, x
li $t0, 15
sw $t0, y
lw $t1, x
addi $t0, $t1, 8
sw $t0, result
lw $t1, result
addi $t0, $t1, -4
sw $t0, result
lw $t1, x
addi $t0, $t1, 5
la $t1, numbers
sw $t0, 4($t1)
lw $t1, y
addi $t0, $t1, -2
la $t1, numbers
sw $t0, 12($t1)
li $t0, 2
sw $t0, i
li $t0, 30
lw $t1, i
sll $t2, $t1, 2
la $t1, numbers
add $t1, $t1, $t2
sw $t0, 0($t1)
la $t2, numbers
lw $t1, 4($t2)
la $t3, numbers
lw $t2, 12($t3)
add $t0, $t1, $t2
sw $t0, x
lw $t2, i
sll $t1, $t2, 2
la $t2, numbers
add $t2, $t2, $t1
lw $t0, 0($t2)
sw $t0, y
lw $t1, x
lw $t3, y
add $t2, $t1, $t3
addi $t0, $t2, 10
sw $t0, result
lw $t0, x
move $a0, $t0
li $v0, 1
syscall
li $a0, 10
li $v0, 11
syscall
lw $t0, y
move $a0, $t0
li $v0, 1
syscall
li $a0, 10
li $v0, 11
syscall
lw $t0, result
move $a0, $t0
li $v0, 1
syscall
li $a0, 10
li $v0, 11
syscall
la $t2, numbers
lw $t0, 4($t2)
move $a0, $t0
li $v0, 1
syscall
li $a0, 10
li $v0, 11
syscall
la $t2, numbers
lw $t0, 8($t2)
move $a0, $t0
li $v0, 1
syscall
li $a0, 10
li $v0, 11
syscall
la $t2, numbers
lw $t0, 12($t2)
move $a0, $t0
li $v0, 1
syscall
li $a0, 10
li $v0, 11
syscall
li $v0, 10
syscall