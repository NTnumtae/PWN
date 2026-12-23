## Binary information

- `./callme`
```
└─$ ./callme 
callme by ROP Emporium
x86_64

Hope you read the instructions...

> 
```
- `file`
```
└─$ file callme 
callme: ELF 64-bit LSB executable, x86-64, version 1 (SYSV), dynamically linked, interpreter /lib64/ld-linux-x86-64.so.2, for GNU/Linux 3.2.0, BuildID[sha1]=e8e49880bdcaeb9012c6de5f8002c72d8827ea4c, not stripped
```
- `pwn checksec`
```
└─$ pwn checksec callme 
    Arch:       amd64-64-little
    RELRO:      Partial RELRO
    Stack:      No canary found
    NX:         NX enabled
    PIE:        No PIE (0x400000)
    RUNPATH:    b'.'
    Stripped:   No
```
- `objdump` we see that in `<usefulFunction>` it called three function so these function exist in plt entry. There is also `<usefulGadget>` which contain the pop gadget to set `rdi` `rsi` `rdx` which is the first three arguments, respectively, in x86_64 calling convention.
```
00000000004006f0 <callme_three@plt>:
0000000000400720 <callme_one@plt>:
0000000000400740 <callme_two@plt>:

00000000004008f2 <usefulFunction>:

  400905:       e8 e6 fd ff ff          call   4006f0 <callme_three@plt>
  ...
  400919:       e8 22 fe ff ff          call   400740 <callme_two@plt>
  ...
  40092d:       e8 ee fd ff ff          call   400720 <callme_one@plt>
  ...

000000000040093c <usefulGadgets>:
  40093c:       5f                      pop    rdi
  40093d:       5e                      pop    rsi
  40093e:       5a                      pop    rdx
  40093f:       c3                      ret
```

## Exploit
From the challenge instruction, it said that we have to call the function `calleme_one`, `callme_two` and `callme_three` in order with the argument `0xdeadbeefdeadbeef` `0xcafebabecafebabe` `0xd00df00dd00df00d` as first, second and third argument.

Our goal is to set `rdi=0xdeadbeefdeadbeef` `rsi=0xcafebabecafebabe` `rdx=0xcafebabecafebabe` according to x86_64 calling convention using pop gadget and call function.
Note: We have to set these three register value first before call each function. Because after it execute some function, these value might be changed.

Here is a stack after send payload and after running the python script we got the flag.

![stack](./images/stack.jpg)

![result](./images/result.png)