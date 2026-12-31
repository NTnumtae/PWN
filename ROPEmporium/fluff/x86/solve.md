## Binary Information
- `./fluff32`
```
fluff by ROP Emporium
x86

You know changing these strings means I have to rewrite my solutions...
> 
```
- `file`
```
└─$ file fluff32 
fluff32: ELF 32-bit LSB executable, Intel i386, version 1 (SYSV), dynamically linked, interpreter /lib/ld-linux.so.2, for GNU/Linux 3.2.0, BuildID[sha1]=6da69ceae0128f63bb7160ba66f9189a126fdd86, not stripped
```
- `pwn checksec`
```
└─$ pwn checksec ./fluff32 
    Arch:       i386-32-little
    RELRO:      Partial RELRO
    Stack:      No canary found     # Able to perform buffer overflow without canary leaking need.
    NX:         NX enabled          # Unable to execute code from the stack.
    PIE:        No PIE (0x8048000)  # Binary address not change.
    RUNPATH:    b'.'
    Stripped:   No
```
For this challenge, again, we have to write `"flag.txt"` string in `bss` then call `print_file` with that address as a first argument. 
The difference is the binary didn't give directly write gadget like `mov` as before. It give us the strange gadget instead.

- `objdump` shows us the `print_file` at plt entry because `<usefulFunction>` called it, eventhough it was not executed. It also show the gadget as follow.
```
080483d0 <print_file@plt>:

08048543 <questionableGadgets>:
 8048543:       89 e8                   mov    eax,ebp
 8048545:       bb ba ba ba b0          mov    ebx,0xb0bababa
 804854a:       c4 e2 62 f5 d0          pext   edx,ebx,eax
 804854f:       b8 ef be ad de          mov    eax,0xdeadbeef
 8048554:       c3                      ret
 8048555:       86 11                   xchg   BYTE PTR [ecx],dl
 8048557:       c3                      ret
 8048558:       59                      pop    ecx
 8048559:       0f c9                   bswap  ecx
 804855b:       c3                      ret
```

There are three interesting gadget that we can use to write `"flag.txt"` string as we need in the `bss`.

Let's see how each gadget work.

**pext**
`pext dest, src, mask`
This instruction is Parallel Bit Extract. It extract bits from `src` to `dest`. The bits copied were specified by `mask`. Then all of remaining bits will be set to 0.
For example:
```
mov rcx, 0xB6C972E5A74C19F5
mov rax, 0x8041200802104409
pext rdx, rcx, rax

rcx: 1011011011001001011100101110010110100111010011000001100111110101
rax: 1000000001000001001000000000100000000010000100000100010000001001
     |        |     |  |         |         |    |     |   |      |  |
                                                          |||||||||||
rdx: 0000000000000000000000000000000000000000000000000000011110100001
```
ref: https://www.felixcloutier.com/x86/pext

**xchg**
`xchg reg1, reg2`
This is just the swap instruction. It swap the value in `reg1` and `reg2`(the operand can be either buffer or register).
For example:
```
mov ecx, 0x404050   ; 0x404050: "abcd"
mov dl, 'c'
xchg BYTE PTR [ecx], dl

; 0x404050: "cbcd"
; dl='a'
```

ref: https://www.felixcloutier.com/x86/xchg

**bswap**
`bswap reg`
This instruction is just swap the byte order of the data store in register. It just flip between little-endian and big-endian.
For example:
```
mov eax, 0x12345678
bswap eax   ; eax = 0x78563412
```

ref: https://c9x.me/x86/html/file_module_x86_id_21.html

## Exploit
To write `"flag.txt"` string into `bss`, I do this:
1. Set the `mask` to get these character `f`, `l`, `a`, `g`, `.`, `t`, `x` from `0xb0bababa`.
2. `pext` to put those character into `edx`.
3. `bswap` to set `ecx` to store the bss address where to write.
4. `xchg` to write each character.
5. After get `"flag.txt"` string, call `print_file`.

By ran the exploit script, the string should go like this.

![f](./images/f.png)

![l](./images/l.png)

![a](./images/a.png)

![g](./images/g.png)

![dot](./images/dot.png)

![t](./images/t.png)

![x](./images/x.png)

![full](./images/full.png)

Here is the flag.

![result](./images/result.png)