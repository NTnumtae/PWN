## Binary Information
- `./pivot`. After ran the program, you could see the program leaked address of something. Beside from that, it read input two times. We'll figured out what it does in next few step.
```
└─$ ./pivot     
pivot by ROP Emporium
x86_64

Call ret2win() from libpivot
The Old Gods kindly bestow upon you a place to pivot: 0x7f85729e5f10
Send a ROP chain now and it will land there
> AAAAAAAA
Thank you!

Now please send your stack smash
> BBBBBBBB
Thank you!

Exiting
```
- `file`
```
└─$ file pivot  
pivot: ELF 64-bit LSB executable, x86-64, version 1 (SYSV), dynamically linked, interpreter /lib64/ld-linux-x86-64.so.2, for GNU/Linux 3.2.0, BuildID[sha1]=0e9fb878206e1858b042597fd36c51aa07497121, not stripped
```
- `pwn checksec`
```
└─$ pwn checksec ./pivot
    Arch:       amd64-64-little
    RELRO:      Partial RELRO
    Stack:      No canary found
    NX:         NX enabled
    PIE:        No PIE (0x400000)
    RUNPATH:    b'.'
    Stripped:   No
```
Let's figured out how the program does. What is the address it leak and why it input two times.
- `ghidra`

In `main()`, the program does:
- `malloc()` with size of `0x1000000`. 
- Return address was stored in `ptr`. 
- Called `pwnme` with `ptr+0xffff00` as a first argument.

![main](./images/main.png)

Note: The request size was big enough so allocated chunk would go into `mmap region`.

```
──────────────────────────────────────[ DISASM / x86-64 / set emulate on ]───────────────────────────────────────
b+ 0x40088e <main+71>     call   malloc@plt                  <malloc@plt>
 
 ► ...

pwndbg> x $rax
0x7ffff6a09010: 0x00000000

pwndbg> vmmap
    0x7ffff6a09000     0x7ffff7a0a000 rw-p  1001000       0 [anon_7ffff6a09]    # mmap region
```

![https://www.google.com/url?sa=t&source=web&rct=j&url=https%3A%2F%2Funix.stackexchange.com%2Fquestions%2F611069%2Fmalloc-doesnt-allocate-contiguous-virtual-memory-in-the-heap&ved=0CBoQjhxqFwoTCIi50viy_5gDFQAAAAAdAAAAABBP&opi=89978449](./images/vas.png)


In `pwnme()`, it does:
- Print `param_1` which is the value of `ptr+0xffff00`. So the address we've seen is here.
- `read(0, param_1, 0x100)` with size of `0x100` and placed it to that address.
- `read(0, local_28, 0x40)` with only size of `0x40` into local buffer.

![pwnme](./images/pwnme.png)

Now, inspect the binary using objdump.

- `objdump` show us `foothold_function` at plt. It has plt entry because `<uselessFunction>` called it. This function was imported from given libc and we'll used it in our approach. objdump also show the interesting gadget which was for pivot.
```
0000000000400720 <foothold_function@plt>:

00000000004009bb <usefulGadgets>:
  4009bb:       58                      pop    rax
  4009bc:       c3                      ret
  4009bd:       48 94                   xchg   rsp,rax
  4009bf:       c3                      ret
  4009c0:       48 8b 00                mov    rax,QWORD PTR [rax]
  4009c3:       c3                      ret
  4009c4:       48 01 e8                add    rax,rbp
  4009c7:       c3                      ret
```

- The challenge instruction also said that in the given libc there is `ret2win` function for printing the flag. Here is the function offset.
```
└─$ readelf -sW ./libpivot.so | grep "ret2win"
    18: 0000000000000a81   146 FUNC    GLOBAL DEFAULT   12 ret2win

└─$ readelf -sW ./libpivot.so | grep "foothold_function"
    10: 000000000000096a    19 FUNC    GLOBAL DEFAULT   12 foothold_function
```

## Exploit
The goal is to call `ret2win` in libc, but we don't have `ret2win@plt` to call it directly. Then how can we reach that function.

The answer is `ret2libc` and it need to leak libc address. We already have the path to do that which is `foothold_function@plt`. Just leak its address in libc and we can calculate relative address to reach `ret2win`.

Note: One thing to consider is that `foothold_function` was not called during the normal execution so `got` entry won't contain that function address. Instead, `foothold_function`'s got entry contains address of plt stub all the way until program end, waiting for lazy binding. Here is the picture right before the program exit.

![got entry](./images/normal_got.png)


Exploitat approach:
First ROP.
1. Call `foodhold_function` to update got entry.
2. Leak `foodhold_function@libc` address and then calculate `ret2win@libc` address.
3. Return to `main` so we can do rop again.
Second ROP.
4. Call `ret2win` and get the flag.

Note: We have to do pivot because the stack does not have enough of space for our payload.

This diagram shows how the exploit payload works from A->B->C->D respectively.

Note: The address start with 0x7f... won't be the same due to ASLR. The value in diagram is what I saw at the time script ran.

![pivot_1](./images/pivot_1.jpg)

![pivot_2](./images/pivot_2.jpg)

Here is the result.

![result](./images/result.png)