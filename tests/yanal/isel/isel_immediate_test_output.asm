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
li $t2, 8
add $t0, $t1, $t2
sw $t0, result
lw $t2, result
li $t1, 4
sub $t0, $t2, $t1
sw $t0, result
lw $t1, x
li $t2, 5
add $t0, $t1, $t2
li $t2, 1
sll $t1, $t2, 2
la $t2, numbers
add $t2, $t2, $t1
sw $t0, 0($t2)
lw $t2, y
li $t1, 2
sub $t0, $t2, $t1
li $t1, 3
sll $t2, $t1, 2
la $t1, numbers
add $t1, $t1, $t2
sw $t0, 0($t1)
li $t0, 2
sw $t0, i
li $t0, 30
lw $t1, i
sll $t2, $t1, 2
la $t1, numbers
add $t1, $t1, $t2
sw $t0, 0($t1)
li $t2, 1
sll $t3, $t2, 2
la $t2, numbers
add $t2, $t2, $t3
lw $t1, 0($t2)
li $t3, 3
sll $t4, $t3, 2
la $t3, numbers
add $t3, $t3, $t4
lw $t2, 0($t3)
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
li $t3, 10
add $t0, $t2, $t3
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
li $t3, 1
sll $t2, $t3, 2
la $t3, numbers
add $t3, $t3, $t2
lw $t0, 0($t3)
move $a0, $t0
li $v0, 1
syscall
li $a0, 10
li $v0, 11
syscall
li $t3, 2
sll $t2, $t3, 2
la $t3, numbers
add $t3, $t3, $t2
lw $t0, 0($t3)
move $a0, $t0
li $v0, 1
syscall
li $a0, 10
li $v0, 11
syscall
li $t3, 3
sll $t2, $t3, 2
la $t3, numbers
add $t3, $t3, $t2
lw $t0, 0($t3)
move $a0, $t0
li $v0, 1
syscall
li $a0, 10
li $v0, 11
syscall
li $v0, 10
syscall