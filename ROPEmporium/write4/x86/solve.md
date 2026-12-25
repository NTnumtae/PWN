## Binary information
- `./write432`. The program wait for input.
```
write4 by ROP Emporium
x86

Go ahead and give me the input already!

> 
```
- `file`
```
└─$ file write432
write432: ELF 32-bit LSB executable, Intel i386, version 1 (SYSV), dynamically linked, interpreter /lib/ld-linux.so.2, for GNU/Linux 3.2.0, BuildID[sha1]=7142f5deace762a46e5cc43b6ca7e8818c9abe69, not stripped
```
- `pwn checksec`
```
└─$ pwn checksec ./write432
    Arch:       i386-32-little
    RELRO:      Partial RELRO
    Stack:      No canary found     # Buffer overflow without leak canary
    NX:         NX enabled          # Unavailable to execute on stack
    PIE:        No PIE (0x8048000)  # Binary address does not random
    RUNPATH:    b'.'
    Stripped:   No
```
- `ghidra`. `main` call `pwnme` which was imported from given libc. `usefulFunction` call `print_file` which will print the file where the name was set as a first argument and it also was imported from given libc.

![main](./images/main.png)

![usefulFunction](./images/usefulFunction.png)

- `objdump`. There is `usefulGadget` which we can used to write the data stored in `ebp` on the address stored as a value of `edi`. As we saw, this gadget related to `edi` and `ebp` so we need to find other gadget to set these two register.
```
080483d0 <print_file@plt>:

08048543 <usefulGadgets>:
 8048543:       89 2f                   mov    DWORD PTR [edi],ebp
 8048545:       c3                      ret
```
- `ROPgadget`
```
└─$ ROPgadget --binary ./write432 | grep "pop"
0x080485aa : pop edi ; pop ebp ; ret
```
- `gdb`. Determine the address for writing `flag.txt` string.
```
pwndbg> info file
0x0804a020 - 0x0804a024 is .bss

pwndbg> x/5gx 0x0804a020
0x804a020 <completed.7283>:     0x0000000000000000      0x0000000000000000
0x804a030:      0x0000000000000000      0x0000000000000000
0x804a040:      0x0000000000000000
```

Important rop chain component.
- `0x080483d0`: print_file@plt
- `0x08048543`: mov dword ptr [edi], ebp.
- `0x080485aa`: pop edi; pop ebp; ret
- `0x0804a030`: .bss

## Exploit
The goal is to write the string `flag.txt` in `.bss` section then call `print_file` and set the address of flag.txt as a first argument.
Note: There is few thing differ from 64 bits binary. This 32 bits binary, all register can hold only 4 bytes at a time. The `flag.txt` string is 8 bytes so we have to write in `.bss` two times.

After our payload was execute, here is the result.
1. First writing

![first_write](./images/first_write.png)

2. Second writing

![second_write](./images/second_write.png)

Result

![result](./images/result.png)