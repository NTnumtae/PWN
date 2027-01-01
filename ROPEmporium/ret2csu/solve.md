This challenge wanted us to call `ret2win(0xdeadbeefdeadbeef, 0xcafebabecafebabe, 0xd00df00dd00df00d)` with the correct three arguments.

## Binary Information
- `./ret2csu`. After ran the program, it printed the promt and waited for input.
```
└─$ ./ret2csu
ret2csu by ROP Emporium
x86_64

Check out https://ropemporium.com/challenge/ret2csu.html for information on how to solve this challenge.

> 
```
- `file`
```
└─$ file ret2csu  
ret2csu: ELF 64-bit LSB executable, x86-64, version 1 (SYSV), dynamically linked, interpreter /lib64/ld-linux-x86-64.so.2, for GNU/Linux 3.2.0, BuildID[sha1]=f722121b08628ec9fc4a8cf5abd1071766097362, not stripped
```
- `pwn checksec`
```
└─$ pwn checksec ./ret2csu
    Arch:       amd64-64-little
    RELRO:      Partial RELRO
    Stack:      No canary found
    NX:         NX enabled
    PIE:        No PIE (0x400000)
    RUNPATH:    b'.'
    Stripped:   No
```
- `objdump` told us the address of `ret2win@plt` because it was called by `<usefulFunction>`, eventhough it was not executed.
```
0000000000400510 <ret2win@plt>:
```
## Exploit
To call `ret2win` to get the flag, we have to set the correct value for `rdi`, `rsi` and `rdx`. But the `ROPgadget` doesn't show any gadget to set `rdx` directly because this binary doesn't have.

To complete this, we have to use some of instructions from `<__libc_csu_init>` shows below.

```
0000000000400640 <__libc_csu_init>:
  ...
  400680:       4c 89 fa                mov    rdx,r15                          # mov_stuff
  400683:       4c 89 f6                mov    rsi,r14
  400686:       44 89 ef                mov    edi,r13d
  400689:       41 ff 14 dc             call   QWORD PTR [r12+rbx*8]
  40068d:       48 83 c3 01             add    rbx,0x1
  400691:       48 39 dd                cmp    rbp,rbx
  400694:       75 ea                   jne    400680 <__libc_csu_init+0x40>
  400696:       48 83 c4 08             add    rsp,0x8
  40069a:       5b                      pop    rbx                              # pop_chain
  40069b:       5d                      pop    rbp
  40069c:       41 5c                   pop    r12
  40069e:       41 5d                   pop    r13
  4006a0:       41 5e                   pop    r14
  4006a2:       41 5f                   pop    r15
  4006a4:       c3                      ret
  ...
```
Note: This bunch of instruction was binded to binary when it was compiled with libc version <= 2.33. It is very useful function symbols because it can be used to set almost all important registers and called the function.

## Exploit
From these gadgets we can set `rdx` and `rsi` to the value we need but not for `rdi` because it set only lower 32 bits and the higher 32 bits would be set to 0. So we have to find the gadget to set `rdi` seperately.
```
0x00000000004006a3 : pop rdi ; ret
```

After we do buffer overflow, we have to do:
1. Return to `pop_chain`. 
- Set `rbx = 0` and `rbp = 1` not to loop it when `cmp rbp, rbx`.
- `r15 =  0xd00df00dd00df00d`, `r14 = 0xcafebabecafebabe` for the next `mov` step.
- `r12+rbx*8` to the address contains valid function address. Fortunately, there is the the address contains the address of `<_fini>`.

![dynamic](./images/dynamic.png)

```
0x600e48 : 0x4006b4 <_fini>
0x4006b4 <_fini>: sub rsp, 0x8; add rsp 0x8; ret
```
2. Return to `mov_stuff`.
- To set `rdx = 0xd00df00dd00df00d` and `rbx = 0xcafebabecafebabe`.
- Call `<_fini>` (valid function called).
- Execute instruction all the way until `ret`
3. Return to `pop_rdi` to set `rdi = 0xdeadbeefdeadbeef`.
4. Call `ret2win`.

After set these register, we will got the correct value for `ret2win`'s arguments.

![register](./images/register.png)

Here is the result.

![result](./images/result.png)
