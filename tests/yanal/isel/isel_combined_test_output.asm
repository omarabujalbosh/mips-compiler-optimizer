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
li $t2, 5
add $t0, $t1, $t2
sw $t0, z
lw $t2, y
li $t1, 3
sub $t0, $t2, $t1
sw $t0, result
li $t0, 10
li $t1, 0
sll $t2, $t1, 2
la $t1, arr
add $t1, $t1, $t2
sw $t0, 0($t1)
li $t0, 25
li $t1, 2
sll $t2, $t1, 2
la $t1, arr
add $t1, $t1, $t2
sw $t0, 0($t1)
li $t0, 40
li $t1, 4
sll $t2, $t1, 2
la $t1, arr
add $t1, $t1, $t2
sw $t0, 0($t1)
li $t2, 2
sll $t3, $t2, 2
la $t2, arr
add $t2, $t2, $t3
lw $t1, 0($t2)
li $t3, 4
sll $t4, $t3, 2
la $t3, arr
add $t3, $t3, $t4
lw $t2, 0($t3)
add $t0, $t1, $t2
sw $t0, x
li $t1, 0
sll $t3, $t1, 2
la $t1, arr
add $t1, $t1, $t3
lw $t2, 0($t1)
li $t1, 5
sub $t0, $t2, $t1
sw $t0, y
lw $t2, x
lw $t3, y
add $t1, $t2, $t3
li $t3, 7
add $t0, $t1, $t3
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
li $t3, 0
sll $t1, $t3, 2
la $t3, arr
add $t3, $t3, $t1
lw $t0, 0($t3)
move $a0, $t0
li $v0, 1
syscall
li $a0, 10
li $v0, 11
syscall
li $t3, 2
sll $t1, $t3, 2
la $t3, arr
add $t3, $t3, $t1
lw $t0, 0($t3)
move $a0, $t0
li $v0, 1
syscall
li $a0, 10
li $v0, 11
syscall
li $t3, 4
sll $t1, $t3, 2
la $t3, arr
add $t3, $t3, $t1
lw $t0, 0($t3)
move $a0, $t0
li $v0, 1
syscall
li $a0, 10
li $v0, 11
syscall
li $v0, 10
syscall