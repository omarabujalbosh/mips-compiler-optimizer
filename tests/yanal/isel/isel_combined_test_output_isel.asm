.data
arr: .space 24
x: .word 0
y: .word 0
z: .word 0
result: .word 0

.text
.globl main
main:
li $t0, 10
sw $t0, x
li $t0, 20
sw $t0, y
lw $t1, x
addi $t0, $t1, 5
sw $t0, z
lw $t1, y
addi $t0, $t1, -3
sw $t0, result
li $t0, 10
la $t1, arr
sw $t0, 0($t1)
li $t0, 25
la $t1, arr
sw $t0, 8($t1)
li $t0, 40
la $t1, arr
sw $t0, 16($t1)
la $t2, arr
lw $t1, 8($t2)
la $t3, arr
lw $t2, 16($t3)
add $t0, $t1, $t2
sw $t0, x
la $t1, arr
lw $t2, 0($t1)
addi $t0, $t2, -5
sw $t0, y
lw $t1, x
lw $t3, y
add $t2, $t1, $t3
addi $t0, $t2, 7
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
la $t2, arr
lw $t0, 0($t2)
move $a0, $t0
li $v0, 1
syscall
li $a0, 10
li $v0, 11
syscall
la $t2, arr
lw $t0, 8($t2)
move $a0, $t0
li $v0, 1
syscall
li $a0, 10
li $v0, 11
syscall
la $t2, arr
lw $t0, 16($t2)
move $a0, $t0
li $v0, 1
syscall
li $a0, 10
li $v0, 11
syscall
li $v0, 10
syscall